# HadePanda

**HadePanda** is a Ragnarok Online emulator project based on the upstream [brHades](https://github.com/AoShinRO/brHades), with selected compatible improvements and feature integrations from [PandasWS/Pandas](https://github.com/PandasWS/Pandas).

> This repository is the HadePanda-branded development fork. The upstream project identity and licensing notices are retained for attribution and compatibility.

## Project principles

- Preserve the original brHades architecture, behavior, custom code, and existing data compatibility.
- Integrate selected Pandas features through explicit architecture and dependency reviews; never replace the codebase wholesale with Pandas.
- Keep packet formats, SQL schemas, configuration contracts, and externally consumed APIs compatible unless a separately documented migration is designed.
- Use **HadePanda** for user-facing branding, server console titles, application display names, documentation, Visual Studio solution/project display names, executable names, and internal project-owned identifiers where safe.
- Retain upstream identifiers only where required for source attribution, license notices, upstream URLs, compatibility symbols, protocol/database contracts, or third-party dependencies.

## Development

- Core fork: https://github.com/forever5206526/brHades
- Upstream source: https://github.com/AoShinRO/brHades
- Pandas reference: https://github.com/PandasWS/Pandas/tree/develop
- Official project progress: https://github.com/forever5206526/HadePanda

The Visual Studio solution and build workflows are being migrated to the HadePanda name in a dedicated branch. Until that migration is complete, use the solution/build filenames that are actually present in the checked-out revision.

## Build and compatibility

Build requirements and supported configurations must be taken from the checked-in Visual Studio projects and CI workflows. Do not assume a build has passed unless the corresponding build job or local build log is available.

## License

This project retains the upstream license and copyright notices. See [LICENSE](LICENSE) and the original [brHades project](https://github.com/AoShinRO/brHades).
