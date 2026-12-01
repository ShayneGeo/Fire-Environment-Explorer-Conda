# Publish the independent FEE Conda repository

1. Create a new private repository at https://github.com/new, for example `Fire-Environment-Explorer-Conda`. Leave README, .gitignore and license unselected.
2. Extract the complete repository ZIP. Upload the contents of `Fire-Environment-Explorer-Conda`, not the ZIP or enclosing folder. Commit to main.
3. If hidden files were skipped, create `.github/workflows/build-conda.yml` and `.gitignore` in the browser and paste the matching files from the extracted folder. Verify both paths on GitHub.
4. Actions > Build Conda Windows installer > Run workflow. Leave publish unchecked. Download `FEE-Conda-Windows-Installer` after success, extract, and test the EXE on an authorized Windows computer.
5. Run the same workflow again with publish checked. This creates the independent repository's v1.0.0 release with installer and checksum. It does not rely on another repository.
6. Invite authorized pilot users or make the repository public only after release authorization, licensing and service-use review. Share the new repository's `/releases/latest` URL.

The Windows executable is unsigned and may be blocked by SmartScreen or agency policy. Conda packaging is not an exemption; contact IT if blocked. No separate Python or Conda install is needed for users if installation is permitted.
