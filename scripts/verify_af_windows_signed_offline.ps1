# Basic adoption fixture. Runs only on disposable hosted Windows; no external
# signing provider, trust enrollment, installer dependency, network or upload.
$ErrorActionPreference='Stop'
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or $env:OS -ne 'Windows_NT') { throw 'Disposable Windows fixture required' }
$kit=(Resolve-Path "$PSScriptRoot\..\kits\af-windows").Path
$root=Join-Path $env:RUNNER_TEMP ('af-basic-signed-offline-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
$managed=Join-Path $root 'managed'
$data=Join-Path $root 'data'
New-Item -ItemType Directory -Path $data | Out-Null
$canary=Join-Path $data 'keep.txt'
[IO.File]::WriteAllText($canary,'fictional user data')
$canaryHash=(Get-FileHash -LiteralPath $canary).Hash
$cert=& "$kit\scripts\New-AFLocalSigningCertificate.ps1" -Label 'Basic signed offline fixture' -Years 1 -Confirm:$false
$profile=Get-Content -LiteralPath "$kit\templates\windows-distribution\app-dist.example.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$profile.app_id='basic-signed-offline-fixture'
$profile.installer_guid='ff86256e-2a33-46dc-9e82-94920d33089b'
$csc=Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
function Hash([string]$path) { (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() }
function Json([string]$path,$value) {
    [IO.File]::WriteAllText($path,($value|ConvertTo-Json -Depth 8),[Text.UTF8Encoding]::new($false))
}
function Build-Version([string]$version,[bool]$good) {
    $dir=Join-Path $root $version
    $raw=Join-Path $dir 'raw'
    New-Item -ItemType Directory -Path $raw -Force | Out-Null
    $profile.version=$version
    $p=Join-Path $dir 'profile.json'
    Json $p $profile
    $exe=Join-Path $raw $profile.exe
    $cs=Join-Path $dir 'Sample.cs'
    $smoke=if($good){'AF-WINDOWS-SMOKE-OK'}else{'BAD'}
    [IO.File]::WriteAllText($cs,('public class Sample {{ public static int Main(string[] args) {{ if(args.Length==1 && args[0]=="--af-update-smoke") System.Console.WriteLine("{0}"); else System.Console.WriteLine("{1}"); return 0; }} }}' -f $smoke,$version))
    & $csc /nologo /target:exe "/out:$exe" $cs | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'Fixture compile failed' }
    $original=Hash $exe
    $plan=Join-Path $dir 'reviewed.json'
    Json $plan @{app_id=$profile.app_id;version=$version;files=@(@{name=$profile.exe;sha256=$original})}
    $out=Join-Path $dir 'result'
    $receipt=& "$kit\scripts\Build-AFWindowsLocalPayload.ps1" -Profile $p -ProfileSha256 (Hash $p) -BuildRoot $raw -ReviewedHashes $plan -ReviewedHashesSha256 (Hash $plan) -CertificateThumbprint $cert.Thumbprint -OutputDirectory $out -OwnReviewedBuild -Confirm:$false
    $r=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
    if ($r.production_eligible -ne $false -or $r.publication_authorized -ne $false -or !$r.cryptographic_signature_verified -or (Hash $exe) -ne $original) { throw 'Local receipt invalid' }
    foreach($entry in $r.files) {
        $file=Join-Path $out ('package\'+$entry.name)
        if ((Hash $file) -ne $entry.sha256 -or (Get-Item -LiteralPath $file).Length -ne $entry.size) { throw 'Payload receipt mismatch' }
    }
    $manifest=Join-Path $out 'package\manifest.json'
    $zip=Join-Path $out ('package\'+$profile.app_id+'-update.zip')
    $digest=($r.files|Where-Object {$_.name -eq 'manifest.json'}).sha256
    return @{Profile=$p;Manifest=$manifest;Zip=$zip;Digest=$digest;Version=$version;Signed=Join-Path $out ('signed\'+$profile.exe)}
}
function Worker([string]$p,[string[]]$arguments,[int]$expected=0) {
    $result=& python "$kit\scripts\windows_update_worker.py" --profile $p --managed-root $managed @arguments
    if ($LASTEXITCODE -ne $expected) { throw "Unexpected worker exit: $LASTEXITCODE expected $expected ($($arguments[0]))" }
    return ($result -join "\n").Trim()
}
function Apply-Version($bundle,[string]$command='apply',[int]$expected=0,[string]$digest=$bundle.Digest,[string]$archive=$bundle.Zip) {
    Worker $bundle.Profile @($command,'--manifest',$bundle.Manifest,'--archive',$archive,'--trusted-manifest-sha256',$digest,'--confirm') $expected | Out-Null
}
function Verify-Active($bundle) {
    if ((Worker $bundle.Profile @('launch')) -ne $bundle.Version) { throw 'Wrong active app' }
    $active=Join-Path $managed ('versions\'+$bundle.Version+'\'+$profile.exe)
    if ((Hash $active) -ne (Hash $bundle.Signed)) { throw 'Installed EXE differs from signed copy' }
    if ((Get-AuthenticodeSignature -LiteralPath $active).SignerCertificate.Thumbprint -ne $cert.Thumbprint) { throw 'Installed signer mismatch' }
    if ((Hash $canary) -ne $canaryHash) { throw 'Data changed' }
}
try {
    $a=Build-Version '0.1.0' $true
    $b=Build-Version '0.2.0' $true
    $c=Build-Version '0.3.0' $false
    # Explicit offline approval uses an independently reviewed manifest digest
    # from our own build receipt, never the public online trust path.
    Apply-Version $a 'bootstrap'
    Verify-Active $a
    $tamperDir=Join-Path $root 'tampered'
    New-Item -ItemType Directory -Path $tamperDir | Out-Null
    $tamper=Join-Path $tamperDir ([IO.Path]::GetFileName($b.Zip))
    [IO.File]::Copy($b.Zip,$tamper,$false)
    [IO.File]::AppendAllText($tamper,'changed')
    Apply-Version $b 'apply' 2 $b.Digest $tamper
    Verify-Active $a
    Apply-Version $b 'apply' 2 ('0'*64)
    Verify-Active $a
    Apply-Version $b
    Verify-Active $b
    Apply-Version $a 'bootstrap'
    Verify-Active $b
    Apply-Version $c 'apply' 2
    Verify-Active $b
    Worker $b.Profile @('recover','--confirm') | Out-Null
    $state=Worker $b.Profile @('status') | ConvertFrom-Json
    if ($null -ne $state.pending) { throw 'Recovery incomplete' }
    Worker $b.Profile @('rollback','--confirm') | Out-Null
    Verify-Active $a
    Apply-Version $b 'apply' 2
    Verify-Active $a
    Write-Host 'Basic signed offline adoption: actual signed A/B, tampered ZIP/digest rejection, reinstall preservation, failed C recovery, rollback/high-water, signed bytes and data preservation PASS'
} finally {
    # The disposable runner and its fixture certificate are not distributed.
    # No change to any Windows trusted-root store.
}
