& {
    $ErrorActionPreference = "Stop"

    $Repo = "D:\diagnostico-de-enfermedades-en-cultivos"
    $Workspace = "D:\diagnostico-cultivos-LEE"

    $Base = Join-Path $Workspace `
        "auditoria\W67\W67.6_dependencies"

    $Functional = Join-Path $Base "functional"
    $Installation = Join-Path $Base "installation"
    $Wheelhouse = Join-Path $Base "wheelhouse"

    $Output = Join-Path $Functional `
        "final_consolidation"

    $Python = Join-Path $Workspace `
        "environments\gradio-e1-cpu\Scripts\python.exe"

    $MainPython = Join-Path $Repo `
        ".venv\Scripts\python.exe"

    $BuildPython = Join-Path $Workspace `
        "environments\antlr-build-cpu\Scripts\python.exe"

    $Completion = Join-Path $Functional `
        "W67.6.4.5.7_completion.json"

    function Require {
        param([bool]$Condition, [string]$Message)

        if (-not $Condition) {
            throw $Message
        }
    }

    function SHA {
        param([string]$Path)

        return (
            Get-FileHash -LiteralPath $Path `
                -Algorithm SHA256
        ).Hash.ToLower()
    }

    function Read-Json {
        param([string]$Path)

        return (
            Get-Content -LiteralPath $Path `
                -Raw -Encoding UTF8 |
            ConvertFrom-Json
        )
    }

    function Save-Json {
        param([string]$Path, $Data)

        Require `
            (-not (Test-Path -LiteralPath $Path)) `
            "Evidence already exists: $Path"

        [System.IO.File]::WriteAllText(
            $Path,
            ($Data | ConvertTo-Json -Depth 30),
            (New-Object System.Text.UTF8Encoding($false))
        )
    }

    function Snapshot {
        param([string]$Interpreter)

        $Lines = @(
            & $Interpreter -I -B -m pip `
                --disable-pip-version-check freeze --all
        )

        Require `
            ($LASTEXITCODE -eq 0) `
            "Environment snapshot failed"

        return (($Lines | Sort-Object) -join "`n")
    }

    $Checks = New-Object `
        "System.Collections.Generic.List[object]"

    function Check {
        param(
            [string]$Id,
            [bool]$Condition,
            [string]$Description
        )

        $Status = if ($Condition) {
            "PASS"
        } else {
            "FAIL"
        }

        $Checks.Add(
            [ordered]@{
                id = $Id
                status = $Status
                description = $Description
            }
        )

        Write-Host "[$Id] $Status | $Description"

        Require $Condition $Description
    }

    Set-Location -LiteralPath $Repo

    $Timer = [Diagnostics.Stopwatch]::StartNew()

    Write-Host "`n===================================================="
    Write-Host "CONSOLIDACION DEFINITIVA - W67.6.4.5.7"
    Write-Host "===================================================="

    Require `
        (-not (Test-Path -LiteralPath $Output)) `
        "Consolidation directory already exists"

    Require `
        (-not (Test-Path -LiteralPath $Completion)) `
        "Completion report already exists"

    # ==================================================
    # 1. HISTORICAL EVIDENCE
    # ==================================================

    Write-Host "`n[1] CADENA DE EVIDENCIAS HISTORICAS"

    $Historical = @(
        @{
            stage = "W67.6.4.3"
            path = Join-Path $Wheelhouse `
                "final\W67.6.4.3_completion.json"
            sha256 = "bc34f446d0cf9a6a075c67422b92ebab79eeda7535c7680e79634cb5f944ce2d"
            status = "WHEELHOUSE_READY_FOR_OFFLINE_INSTALLATION"
        },
        @{
            stage = "W67.6.4.4.1"
            path = Join-Path $Installation `
                "W67.6.4.4.1_preflight.json"
            sha256 = "21c2970bee8c6429f3f1e34defdc03b7888ca67e472182c0b932b49fd4db738a"
            status = "OFFLINE_PREFLIGHT_VERIFIED"
        },
        @{
            stage = "W67.6.4.4.2"
            path = Join-Path $Installation `
                "W67.6.4.4.2_completion.json"
            sha256 = "de76878eb8327fe7253dc357c2e470223d07d7486f25adcbd8d544bd5c1b2e55"
            status = "OFFLINE_DRY_RUN_VERIFIED"
        },
        @{
            stage = "W67.6.4.4.3"
            path = Join-Path $Installation `
                "W67.6.4.4.3_completion.json"
            sha256 = "ab03049261643b0cf61334df2689320c5948a30675144c3e2fb1ef41ef183ae8"
            status = "OFFLINE_INSTALLATION_COMPLETED"
        },
        @{
            stage = "W67.6.4.4.4"
            path = Join-Path $Installation `
                "W67.6.4.4.4_completion.json"
            sha256 = "11e55faf13126a99c648200271b4994476407b3ee5a64e9695c8f5a73f331154"
            status = "INSTALLED_ENVIRONMENT_INTEGRITY_VERIFIED"
        },
        @{
            stage = "W67.6.4.5.1_2"
            path = Join-Path $Functional `
                "W67.6.4.5.1_2_completion.json"
            sha256 = "1c284580f868605591f4c3dcbf4fbc2400bae70234961cf926910ff71048121c"
            status = "IMPORTS_AND_RUNTIME_VERIFIED"
        },
        @{
            stage = "W67.6.4.5.3"
            path = Join-Path $Functional `
                "W67.6.4.5.3_completion.json"
            sha256 = "d3b6abc1ea3ed39b909e8a20a9a214886007226cb92d1a99f0d5eae829c06955"
            status = "E1_MODEL_LOADING_VERIFIED"
        },
        @{
            stage = "W67.6.4.5.4_5"
            path = Join-Path $Functional `
                "W67.6.4.5.4_5_completion.json"
            sha256 = "a047fff854aab2b94a87138cb88c73098969ae9940530aa29808db45e0b3a16f"
            status = "REFERENCE_EQUIVALENCE_VERIFIED"
        },
        @{
            stage = "W67.6.4.5.6"
            path = Join-Path $Functional `
                "W67.6.4.5.6_completion.json"
            sha256 = "ca4654a4fe01aefbd46a5827f85075332f91871105f83ed5eeaeb26c8b0f9061"
            status = "INDEPENDENT_GRADIO_VALIDATION_COMPLETED"
        }
    )

    $Reports = @{}

    foreach ($Entry in $Historical) {

        Require `
            ((SHA $Entry.path) -eq $Entry.sha256) `
            "Historical SHA mismatch: $($Entry.stage)"

        $Reports[$Entry.stage] = Read-Json $Entry.path

        Write-Host "$($Entry.stage): SHA VERIFIED"
    }

    Check "F01" `
        ($Historical.Count -eq 9) `
        "Historical report hashes verified 9/9"

    $StatusesVerified = 0

    foreach ($Entry in $Historical) {

        $Report = $Reports[$Entry.stage]

        if ($Entry.stage -eq "W67.6.4.3") {
            $StatusField = "estado"
        } else {
            $StatusField = "status"
        }

        $Property = $Report.PSObject.Properties[$StatusField]

        Require `
            ($null -ne $Property) `
            "Missing status field: $($Entry.stage)"

        $ActualStatus = [string]$Property.Value

        Require `
            ($ActualStatus -ceq $Entry.status) `
            "Historical status mismatch: $($Entry.stage)"

        $StatusesVerified++

        Write-Host "$($Entry.stage): STATUS VERIFIED"
        Write-Host "    Field: $StatusField"
        Write-Host "    Value: $ActualStatus"
    }

    Check "F02" `
        ($StatusesVerified -eq 9) `
        "Historical approval states verified 9/9"
    # ==================================================
    # 2. OFFLINE LOCK
    # ==================================================

    Write-Host "`n[2] DEPENDENCIAS BLOQUEADAS"

    $Lock = Join-Path $Wheelhouse `
        "final\requirements-offline-lock.txt"

    $LockHash = "781a814521f958d78ddf814b988cba857cd8ecc4a0e7b430df55601df688a1e1"

    Check "F03" `
        ((SHA $Lock) -eq $LockHash) `
        "Offline dependency lock verified"

    # ==================================================
    # 3. INSTALLED DISTRIBUTIONS
    # ==================================================

    Write-Host "`n[3] INVENTARIO ACTUAL"

    $InventoryCode = @'
import importlib.metadata as md
import json
import re

def canonical(name):
    return re.sub(r"[-_.]+", "-", name).lower()

result = {}

for dist in md.distributions():
    name = canonical(dist.metadata["Name"])

    if name in result:
        raise RuntimeError(f"Duplicate distribution: {name}")

    result[name] = dist.version

print(json.dumps(result, sort_keys=True))
'@

    $InventoryText = $InventoryCode | & $Python -I -B -

    Require `
        ($LASTEXITCODE -eq 0) `
        "Installed distribution inventory failed"

    $Inventory = $InventoryText | ConvertFrom-Json

    $Installed = $Reports["W67.6.4.4.3"]

    $Expected = @(
        $Installed.installed_packages.PSObject.Properties
    )

    Require `
        ($Expected.Count -in @(83,84)) `
        "Unexpected historical inventory size"

    $VersionsVerified = 0

    foreach ($Entry in $Expected) {

        $Current = $Inventory.PSObject.Properties[$Entry.Name]

        Require `
            ($null -ne $Current) `
            "Missing distribution: $($Entry.Name)"

        Require `
            ($Current.Value -eq $Entry.Value) `
            "Version mismatch: $($Entry.Name)"

        $VersionsVerified++
    }

    $DistributionCount = @(
        $Inventory.PSObject.Properties
    ).Count

    Check "F04" `
        ($DistributionCount -eq 84 -and `
         $Inventory.pip -eq "23.0.1" -and `
         $VersionsVerified -eq $Expected.Count) `
        "Installed distributions and versions verified"

    Write-Host "Installed distributions: $DistributionCount"
    Write-Host "Locked packages: 83"
    Write-Host "Historical versions verified: $VersionsVerified"

    # ==================================================
    # 4. PROTECTED ENVIRONMENTS
    # ==================================================

    Write-Host "`n[4] CONSERVACION DE ENTORNOS"

    $Browser = Join-Path $Functional `
        "gradio_browser_validation"

    $PreflightPath = Join-Path $Browser `
        "W67.6.4.5.6_browser_preflight.json"

    Require `
        ((SHA $PreflightPath) -eq `
        "91715717d312238c5142e242b3c7a05fd7eafaa528d9b2e92794d0732ac287b1") `
        "Browser preflight changed"

    $Preflight = Read-Json $PreflightPath

    $MainSnapshot = Snapshot $MainPython
    $TargetSnapshot = Snapshot $Python
    $BuildSnapshot = Snapshot $BuildPython

    Check "F05" `
        ($MainSnapshot -eq $Preflight.main_environment -and `
         $TargetSnapshot -eq $Preflight.target_environment -and `
         $BuildSnapshot -eq $Preflight.build_environment) `
        "Protected environment inventories preserved 3/3"

    # ==================================================
    # 5. PROTECTED ARTIFACTS
    # ==================================================

    Write-Host "`n[5] ARTEFACTOS PROTEGIDOS"

    $Artifacts = [ordered]@{
        (Join-Path $Repo "space\model.pte") = `
            "f7a63cfb1a6093f3e4b5333d8feacee56772f77802fbf5ce61c2fcd9a9d0df90"

        (Join-Path $Repo "space\classes.json") = `
            "7dca5bde7c5dbc53d28935e090ba6b252986edbc84affa0ca96d70e2fb5634a1"

        (Join-Path $Repo "models\release\android.pte") = `
            "03af31a1ef902658e0e6c09636f0a4b18dc234dca63becff1dd87587934e5713"
    }

    foreach ($Entry in $Artifacts.GetEnumerator()) {

        Require `
            ((SHA $Entry.Key) -eq $Entry.Value) `
            "Protected artifact changed"

        Write-Host "$(Split-Path $Entry.Key -Leaf): VERIFIED"
    }

    Check "F06" `
        ($Artifacts.Count -eq 3) `
        "Protected artifacts verified 3/3"

    $App = Join-Path $Repo "space\app.py"

    $AppHash = "f9fc1d7cbf1564b3a4d17c5b551ddec0f5026537e3b64f2002f88d0443322ff1"

    Check "F07" `
        ((SHA $App) -eq $AppHash) `
        "Original Gradio application preserved"

    # ==================================================
    # 6. NUMERICAL AND FUNCTIONAL VALIDATION
    # ==================================================

    Write-Host "`n[6] VALIDACION FUNCIONAL HISTORICA"

    $Runtime = $Reports["W67.6.4.5.1_2"]
    $Model = $Reports["W67.6.4.5.3"]
    $Reference = $Reports["W67.6.4.5.4_5"]
    $Gradio = $Reports["W67.6.4.5.6"]

    Check "F08" `
        ($Runtime.checks_passed -eq 21 -and `
         $Model.checks_passed -eq 19 -and `
         $Reference.checks_passed -eq 16 -and `
         $Reference.model_inferences -eq 108 -and `
         $Reference.total_logits -eq 4104 -and `
         $Reference.exact_comparisons -eq 4) `
        "Runtime, model and reference equivalence verified"

    Check "F09" `
        ($Gradio.automated_checks_passed -eq 16 -and `
         $Gradio.manual_checks_passed -eq 14 -and `
         $Gradio.total_checks_failed -eq 0 -and `
         $Gradio.exact_callback_logits -eq 304 -and `
         $Gradio.accumulated_verified_inferences -eq 116 -and `
         $Gradio.accumulated_verified_logits -eq 4408 -and `
         $Gradio.numerical_metrics.exact_equal -eq $true) `
        "Gradio functional validation verified"

    # ==================================================
    # 7. DOCUMENTED INTEGRITY EXCEPTIONS
    # ==================================================

    Write-Host "`n[7] EXCEPCIONES DOCUMENTADAS"

    $Integrity = $Reports["W67.6.4.4.4"]

    Check "F10" `
        ($Integrity.qualification -eq "WITH_DOCUMENTED_EXCEPTIONS" -and `
         $Integrity.approved_exceptions -eq 3 -and `
         $Integrity.unresolved_errors -eq 0 -and `
         $Integrity.unresolved_warnings -eq 0 -and `
         $Integrity.record_modified -eq $false) `
        "Three documented exceptions; no unresolved issues"

    Write-Host "Approved exceptions: 3"
    Write-Host "Unresolved errors: 0"
    Write-Host "Unresolved warnings: 0"
    Write-Host "RECORD modified: NO"

    # ==================================================
    # 8. DEPENDENCY AND SERVER CHECKS
    # ==================================================

    Write-Host "`n[8] DEPENDENCIAS Y SERVIDOR"

    $PipCheck = @(
        & $Python -I -B -m pip `
            --disable-pip-version-check check
    )

    $PipExit = $LASTEXITCODE

    $PipCheck | ForEach-Object {
        Write-Host $_
    }

    Check "F11" `
        ($PipExit -eq 0) `
        "No broken dependency requirements"

    $Listeners = @(
        Get-NetTCPConnection `
            -LocalPort 7860 `
            -State Listen `
            -ErrorAction SilentlyContinue
    )

    Check "F12" `
        ($Listeners.Count -eq 0 -and `
         $Gradio.server_closed -eq $true) `
        "Gradio server closed and port released"

    # ==================================================
    # 9. GIT PROTECTION
    # ==================================================

    Write-Host "`n[9] CONSERVACION GIT"

    $Head = (git rev-parse HEAD).Trim()

    $GitStatus = @(
        git status --porcelain --untracked-files=all
    )

    $Stash = @(git stash list) -join "`n"
    $Tags = @(git show-ref --tags) -join "`n"

    Check "F13" `
        ($Head -eq $Preflight.git_head -and `
         $Head -eq "d3c89d5a09288b723e341c48e58519036d842aec" -and `
         $GitStatus.Count -eq 0 -and `
         $Stash -eq $Preflight.git_stash -and `
         $Tags -eq $Preflight.git_tags) `
        "Git HEAD, working tree, stash and tags preserved"

    # ==================================================
    # 10. SECONDARY GRADIO EVIDENCE
    # ==================================================

    Write-Host "`n[10] EVIDENCIAS SECUNDARIAS GRADIO"

    $AutoDirectory = Join-Path $Functional `
        "gradio_independent_validation"

    $AutoPath = Join-Path $AutoDirectory `
        "W67.6.4.5.6_automated_completion.json"

    $BrowserPath = Join-Path $Browser `
        "W67.6.4.5.6_browser_validation.json"

    $SessionPath = Join-Path $Browser `
        "gradio_browser_attempt_02_session.json"

    $Secondary = [ordered]@{
        $AutoPath = `
            "daf895f9687a02f84aa6ffa6ddd38e0a8b7332208ee7a94a16a4fce15521e8b2"

        $BrowserPath = `
            "7482da88102a2a918ac4b84a283f2dfeaae216340b612409206849f58e00d4bc"

        $SessionPath = `
            "eec08b16011fbfd5e522bcc43c1f90cb637bfc0e9e8e1d93733c751d78075e28"

        $PreflightPath = `
            "91715717d312238c5142e242b3c7a05fd7eafaa528d9b2e92794d0732ac287b1"
    }

    $Auto = Read-Json $AutoPath

    $Secondary[
        (Join-Path $AutoDirectory `
            "W67.6.4.5.6_gradio_validation.json")
    ] = $Auto.report_sha256

    $Secondary[
        (Join-Path $AutoDirectory `
            "gradio_independent_logits.npz")
    ] = $Auto.logits_sha256

    $Secondary[
        (Join-Path $AutoDirectory `
            "gradio_interface_config.json")
    ] = $Auto.interface_config_sha256

    $Secondary[
        (Join-Path $AutoDirectory `
            "validate_independent_gradio.py")
    ] = $Auto.validator_sha256

    $Secondary[
        (Join-Path $Browser `
            "launch_browser_validation.py")
    ] = $Preflight.launcher_sha256

    foreach ($Entry in $Secondary.GetEnumerator()) {

        Require `
            ((SHA $Entry.Key) -eq $Entry.Value) `
            "Secondary evidence mismatch: $($Entry.Key)"

        Write-Host "$(Split-Path $Entry.Key -Leaf): VERIFIED"
    }

    $BrowserData = Read-Json $BrowserPath

    Require `
        ($BrowserData.manual_checks_passed -eq 14 -and `
         $BrowserData.verification_source -eq "USER_CONFIRMED") `
        "Manual verification missing"

    $Screenshots = @($BrowserData.screenshot_inventory)

    Require `
        ($Screenshots.Count -eq 4) `
        "Historical screenshot inventory incomplete"

    foreach ($Image in $Screenshots) {

        Require `
            ((SHA $Image.path) -eq $Image.sha256) `
            "Historical screenshot changed"

        Require `
            ($Image.current_session_capture -eq $false) `
            "Incorrect screenshot provenance"
    }

    Check "F14" `
        ($Secondary.Count -eq 9 -and `
         $Screenshots.Count -eq 4) `
        "Secondary Gradio evidence and historical screenshots verified"

    # ==================================================
    # 11. CONSOLIDATED MANIFEST
    # ==================================================

    Write-Host "`n[11] MANIFIESTO CONSOLIDADO"

    New-Item -ItemType Directory `
        -Path $Output |
        Out-Null

    $Manifest = Join-Path $Output `
        "W67.6.4_final_evidence_manifest.csv"

    $ManifestRows = @(
        foreach ($Entry in $Historical) {

            [pscustomobject]@{
                category = "HISTORICAL_REPORT"
                stage = $Entry.stage
                path = $Entry.path
                bytes = (Get-Item -LiteralPath $Entry.path).Length
                sha256 = $Entry.sha256
            }
        }

        foreach ($Entry in $Secondary.GetEnumerator()) {

            [pscustomobject]@{
                category = "GRADIO_EVIDENCE"
                stage = "W67.6.4.5.6"
                path = $Entry.Key
                bytes = (Get-Item -LiteralPath $Entry.Key).Length
                sha256 = $Entry.Value
            }
        }

        foreach ($Entry in $Artifacts.GetEnumerator()) {

            [pscustomobject]@{
                category = "PROTECTED_ARTIFACT"
                stage = "W67.6.4"
                path = $Entry.Key
                bytes = (Get-Item -LiteralPath $Entry.Key).Length
                sha256 = $Entry.Value
            }
        }

        foreach ($Image in $Screenshots) {

            [pscustomobject]@{
                category = "HISTORICAL_SCREENSHOT"
                stage = "W67.5"
                path = $Image.path
                bytes = (Get-Item -LiteralPath $Image.path).Length
                sha256 = $Image.sha256
            }
        }

        [pscustomobject]@{
            category = "DEPENDENCY_LOCK"
            stage = "W67.6.4.3"
            path = $Lock
            bytes = (Get-Item -LiteralPath $Lock).Length
            sha256 = $LockHash
        }

        [pscustomobject]@{
            category = "ORIGINAL_APPLICATION"
            stage = "W67.6.4.5.6"
            path = $App
            bytes = (Get-Item -LiteralPath $App).Length
            sha256 = $AppHash
        }
    )

    $ManifestRows |
        Export-Csv `
            -LiteralPath $Manifest `
            -NoTypeInformation `
            -Encoding UTF8

    Check "F15" `
        ($ManifestRows.Count -eq 27 -and `
         (Test-Path -LiteralPath $Manifest -PathType Leaf)) `
        "Consolidated evidence manifest generated"

    # ==================================================
    # 12. VERIFY MANIFEST
    # ==================================================

    Write-Host "`n[12] VERIFICACION FINAL DEL MANIFIESTO"

    $LoadedManifest = @(
        Import-Csv -LiteralPath $Manifest
    )

    $Verified = 0

    foreach ($Entry in $LoadedManifest) {

        Require `
            ((SHA $Entry.path) -eq $Entry.sha256) `
            "Final manifest SHA mismatch"

        Require `
            ((Get-Item -LiteralPath $Entry.path).Length -eq `
                [long]$Entry.bytes) `
            "Final manifest size mismatch"

        $Verified++
    }

    Check "F16" `
        ($Verified -eq 27) `
        "Consolidated evidence manifest verified 27/27"

    # ==================================================
    # 13. SAVE FINAL INVENTORY AND CHECKS
    # ==================================================

    $InventoryPath = Join-Path $Output `
        "W67.6.4_final_environment_inventory.json"

    Save-Json $InventoryPath $Inventory

    $ChecksPath = Join-Path $Output `
        "W67.6.4.5.7_final_checks.json"

    Save-Json $ChecksPath $Checks.ToArray()

    $Passed = @(
        $Checks | Where-Object {
            $_.status -eq "PASS"
        }
    ).Count

    Require `
        ($Passed -eq 16 -and $Checks.Count -eq 16) `
        "Final acceptance checks incomplete"

    $Timer.Stop()

    # ==================================================
    # 14. FINAL CONSOLIDATION REPORT
    # ==================================================

    $Summary = [ordered]@{
        stage = "W67.6.4.5.7"

        status = "INDEPENDENT_ENVIRONMENT_CONSOLIDATED"

        qualification = "WITH_DOCUMENTED_EXCEPTIONS"

        timestamp = (Get-Date).ToString("o")

        duration_seconds = $Timer.Elapsed.TotalSeconds

        final_checks_total = 16
        final_checks_passed = 16
        final_checks_failed = 0

        historical_reports_verified = 9
        secondary_gradio_evidence_verified = 9
        consolidated_evidence_verified = 27

        wheelhouse_distributions = 83
        locked_packages_installed = 83
        installed_distributions = 84

        python_version = "3.10.11"
        pip_version = "23.0.1"

        torch_version = $Inventory.torch
        executorch_version = $Inventory.executorch
        gradio_version = $Inventory.gradio
        numpy_version = $Inventory.numpy
        pillow_version = $Inventory.pillow

        approved_integrity_exceptions = 3
        unresolved_integrity_errors = 0
        unresolved_integrity_warnings = 0

        runtime_checks_passed = 21
        model_loading_checks_passed = 19
        reference_validation_checks_passed = 16

        gradio_automated_checks_passed = 16
        gradio_manual_checks_passed = 14

        synthetic_inferences = 100
        reference_real_inferences = 8
        gradio_callback_inferences = 8

        verified_inferences_total = 116
        verified_logits_total = 4408

        reference_exact_comparisons = 4
        callback_exact_logits = 304

        historical_screenshots_reused = 4
        new_screenshots = 0

        browser_manual_verification = "USER_CONFIRMED"
        browser_inferences_included_in_total = $false

        protected_environments_preserved = 3
        protected_artifacts_preserved = 3

        git_head = $Head
        working_tree_clean = $true
        stash_preserved = $true
        tags_preserved = $true

        pip_check = "PASS"
        server_closed = $true
        port_released = $true

        packages_installed_during_consolidation = 0
        inferences_executed_during_consolidation = 0

        manifest_sha256 = (SHA $Manifest)
        environment_inventory_sha256 = (SHA $InventoryPath)
        final_checks_sha256 = (SHA $ChecksPath)

        gradio_completion_sha256 = `
            "ca4654a4fe01aefbd46a5827f85075332f91871105f83ed5eeaeb26c8b0f9061"

        completed_stages = @(
            "W67.6.4.5.7",
            "W67.6.4.5",
            "W67.6.4"
        )

        public_huggingface_deployment_pending = $true

        limitations = @(
            "Three installation integrity exceptions remain documented.",
            "Numerical equivalence does not establish diagnostic accuracy.",
            "Real image validation uses eight historical examples.",
            "Browser validation is user-confirmed.",
            "Historical screenshots are not current-session screenshots.",
            "Manual browser inference count was not instrumented.",
            "No public Hugging Face deployment was performed.",
            "Final manifest verifies selected evidence, not every installed file again."
        )
    }

    Save-Json $Completion $Summary

    # ==================================================
    # 15. FINAL OUTPUT
    # ==================================================

    Write-Host "`n===================================================="
    Write-Host "RESULTADO FINAL W67.6.4.5.7"
    Write-Host "===================================================="

    Write-Host "Historical reports: 9/9"
    Write-Host "Secondary Gradio evidence: 9/9"
    Write-Host "Consolidated evidence: 27/27"
    Write-Host "Final acceptance checks: 16/16"

    Write-Host "Wheelhouse distributions: 83"
    Write-Host "Locked packages installed: 83"
    Write-Host "Installed distributions: 84"

    Write-Host "Documented integrity exceptions: 3"
    Write-Host "Unresolved integrity errors: 0"
    Write-Host "Unresolved integrity warnings: 0"

    Write-Host "Runtime checks: 21/21"
    Write-Host "Model loading checks: 19/19"
    Write-Host "Reference validation checks: 16/16"
    Write-Host "Gradio validation checks: 30/30"

    Write-Host "Verified inferences: 116"
    Write-Host "Verified logits: 4408"

    Write-Host "Protected environments: 3/3"
    Write-Host "Protected artifacts: 3/3"
    Write-Host "Git working tree: CLEAN"
    Write-Host "Pip check: PASS"
    Write-Host "Server closed: YES"

    Write-Host "New packages installed: 0"
    Write-Host "New inferences executed: 0"

    Write-Host "Manifest: $Manifest"
    Write-Host "Manifest SHA-256: $(SHA $Manifest)"

    Write-Host "Completion report: $Completion"
    Write-Host "Report SHA-256: $(SHA $Completion)"

    Write-Host "`nW67.6.4.5.7: COMPLETED"
    Write-Host "W67.6.4.5: COMPLETED"
    Write-Host "W67.6.4: COMPLETED"

    Write-Host "ESTADO: INDEPENDENT_ENVIRONMENT_CONSOLIDATED"
    Write-Host "QUALIFICATION: WITH_DOCUMENTED_EXCEPTIONS"
}