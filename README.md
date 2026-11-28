# Fabric to Zeus

A Python tool that exports selected Fabric mod metadata and resource assets into a **Zeus Lua package draft**.

> **Important:** This does not convert Java bytecode into Lua. It cannot automatically reproduce a Fabric mod's gameplay behavior. It creates a Lua starter file, preserves safe assets, and writes a report describing what still needs to be ported manually.

## Requirements
- Python 3.10 or newer
- No third-party Python packages

## Quick start

Put Fabric `.jar` files in a folder named `mods`, then run:

```bash
python tools/fabric-to-zeus.py mods zeus-mods
```

Each valid jar produces `zeus-mods/<mod-id>.zip` containing `metadata.json`, `main.lua`, `conversion-report.json`, and supported `assets/` files. A `conversion-summary.json` is also written.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Safety limits

Unsafe archive paths are skipped. Exports are limited to 4,096 files, 64 MiB total unpacked data, and 16 MiB per file. Only `assets/` resources and common license/notice files are copied.

## What is not converted

Java bytecode, Fabric entrypoints, mixins, access wideners, nested Java libraries, server code, and native libraries are not translated. A developer must reimplement the mod's behavior against the actual Zeus Lua API. The generated package is a starter/export format; verify it against the Zeus loader version you intend to use.

## GitHub Actions

Every push to `main` and every pull request runs the unit tests.
