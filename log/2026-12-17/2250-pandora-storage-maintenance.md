## 2026-12-17 22:50 — Pandora storage maintenance

Before running. Lookup found no compression shelf job. Oppenheimer and
[the disk comparison](2157-swap-witness.md) point to large repeated
results. Pascal's zip archive changes how readers access a member.
Reuse the operating system's transparent compression instead. Expect
the same SHA-256 for each file, less disk space for the whole set and
no additional work on a second pass. Check dirty, sparse, linked and
untracked inputs separately. This tests storage only.

Run `python -m pandora maintenance --dry-run` and then twice without
the preview flag. On Windows with NTFS and a full d5b5af4d checkout,
145 clean result files (627,058,693 logical bytes) passed SHA-256
verification before and after. Windows reported an estimated 340,367,365
bytes saved. An older checkout at ec7d9443 verified 141 files and saved
335,506,751 bytes. Both reruns found zero candidates. Git status stayed
unchanged. All figures depend on checkout contents, newline settings
and filesystem. No content was added to the Git object store by compression.

`python -m volumes.check_pascal_widths` read the compressed widths file
directly and passed the original checks. Compare the earlier
[selective ZIP experiment](../2026-12-14/1229-supernova-and-singularity-share-selective.md).
This maintenance pass keeps paths and file types for existing readers.
It saves local disk only. Compacting every worktree in the background,
rewriting genomes and reducing repository history are outside this test.

`python -B -S -m unittest pandora.test_maintenance pandora.test_anatomy pandora.test_migration pandora.test_pandora`
covers the real NTFS round trip on Windows, selection, unsupported volumes,
a simulated content change and registration. The first inventory check
caught a missing file in Project IT. Registering the command alone was
insufficient. The changed-byte test now mocks the module's OS reference
without replacing the process environment.
