# Rollback

## What needs rolling back

This run moved, renamed, archived and deleted **nothing**. The complete change set is in
`MIGRATION_MANIFEST.csv` (`CREATE` and `EDIT_APPEND` rows, with SHA-256):

1. `repository_audit/` — a new directory (untracked by Git; nothing else refers to it).
2. `README.md` — a section was appended. **README.md is untracked, so Git cannot restore it.**
   The only restore source is `repository_audit/_superseded/README_pre_audit_20261113.md`
   (SHA-256 `f007eff6a63823f76ef1157dff505c35624ad581b0fc3b037b8ab5cdb1f3b316`).

No Git state changed (HEAD `8777bab`, nothing staged, no commits, tags untouched), so there is no Git rollback.

## Restore the README (safe; do this first if you want it back)

```powershell
cd 'K:\VSEF NEW PAPER'
$bak = 'repository_audit\_superseded\README_pre_audit_20261113.md'
if ((Get-FileHash $bak -Algorithm SHA256).Hash -ieq 'f007eff6a63823f76ef1157dff505c35624ad581b0fc3b037b8ab5cdb1f3b316') {
  Copy-Item $bak README.md -Force
} else { throw 'backup hash mismatch - do not overwrite README.md' }
```

## Remove the audit directory (your decision; I did not run this)

Deleting is irreversible, so it is left to you. After restoring the README:

```powershell
Remove-Item -LiteralPath 'K:\VSEF NEW PAPER\repository_audit' -Recurse
```

It holds ~245 MB, ~165 MB of it earlier inventory generations under `_superseded/` (safe to remove once you trust the current `INVENTORY.csv`). Keeping it costs nothing.

## If you later execute proposed moves (`PROPOSED_BLOCKED` rows)

Record every move in a new manifest with `old_path`, `new_path`, `sha256_before`, `sha256_after`. Same-volume moves
(K: to K:) are renames, so reversing is `Move-Item new old` per row, in reverse order. Before reversing, check
that `old_path` does not exist and that the file at `new_path` still hashes to `sha256_after`. Template:

```powershell
Import-Csv MIGRATION_MANIFEST.csv | Where-Object { $_.action -eq 'MOVE' -and $_.outcome -eq 'DONE' } |
  Sort-Object { [int]$_.seq } -Descending | ForEach-Object {
    if (Test-Path -LiteralPath $_.old_path) { Write-Warning "skip, exists: $($_.old_path)"; return }
    Move-Item -LiteralPath $_.new_path -Destination $_.old_path
  }
```

Remember a move does not repair the absolute paths frozen records embed; only moving back does.
