# MacGacha runtime catalog

The signed list of runtime versions (Wine, DXMT, D3DMetal and compatibility components) that [MacGacha](https://github.com/deruta74/MacGacha) offers in its Dependencies panel. Users never need this repository. The app downloads the catalog from `https://macgacha.lo7ted.com/runtime-catalog/v1/runtime-catalog.json` and checks its Ed25519 signature against the keys built into the app, so the host itself is not trusted. Runtime archives stay in their GitHub releases.

## Layout

- `runtime-catalog.json`: the catalog to publish next.
- `snapshots/r<N>/`: every published revision with its detached signature. These files are never changed. Revision 1 predates signing.
- `baseline/runtime-manifest.json`: a copy of the app's bundled manifest, used to check compatibility.
- `keys/runtime-catalog-public-ed-keys.txt`: the accepted public keys, the same value as `RUNTIME_CATALOG_PUBLIC_ED_KEYS` in the app.
- `scripts/`: validation, signing and the site build.

## Publishing

1. Edit `runtime-catalog.json` and increase `revision`. Keep every earlier descriptor and binding, and never reuse an ID for different bytes.
2. Push to `main`. The publish workflow validates the catalog against the latest snapshot, checks the size and SHA-256 of new archives, signs it, commits `snapshots/r<N>/`, tags `r<N>`, deploys the site and copies the catalog to the `runtime-catalog-v1` release of the app repository for older app versions.
3. The new revision is live within about ten minutes.

If only the copy for older app versions failed, run the workflow by hand with **mirror only** checked.

An app release that changes the bundled manifest, a compiled profile or the signing keys also updates `baseline/` or `keys/` here.
