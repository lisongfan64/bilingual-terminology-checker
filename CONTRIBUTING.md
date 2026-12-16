# Contributing

This is a small, early-stage open-source project under the MIT license. Contributions are welcome, including reproducible bug reports, documentation, regression fixtures and accessibility suggestions.

## Propose a change

1. Search existing issues, then describe the use case and expected behavior.
2. For a bug, include the Python version, command, a minimal **synthetic** input and the actual output.
3. Fork and create a branch; keep the change focused. Run `python -m unittest discover -v`.
4. Open a pull request explaining the change, test coverage and any compatibility risks.

Please avoid proprietary documents, credentials and personal data in issues, commits and fixtures. Do not submit sample data without permission. All included examples are invented for demonstration.

## Review priorities

Correctness and clear limitations come first, followed by reproducibility, portability and usability. A failed test or unexplained change in report behavior should block merging until reviewed. Test additions should reproduce the bug or exercise the new behavior.

## Security

Never probe systems, model endpoints or repositories without authorization. Report a potential vulnerability privately to the repository owner through GitHub's private vulnerability reporting if enabled; otherwise open a minimal issue that asks for a private contact channel without disclosing exploit details.

## Maintenance

The owner is starting a maintenance workflow: review new issues and PRs, document reproducible failures, and publish versioned changes when ready. The project is not claiming a support SLA, external adoption or prior maintenance history.
