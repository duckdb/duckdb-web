---
layout: post
title: "Publishing Custom Extension Repositories for DuckDB"
authors:
  - Carlo Piovesan
  - Geertjan Wielenga
thumb: "/images/blog/thumbs/custom-extension-repositories.svg"
image: "/images/blog/thumbs/custom-extension-repositories.png"
excerpt: "DuckDB 2.0 lets developers publish custom extension repositories and users register them with CREATE EXTENSION REPOSITORY. Extensions are signed to verify authenticity, and repositories can be served from HTTPS, HTTP, S3, or local paths."
tag: release
---

DuckDB 2.0 added the ability to publish your own extension repositories (and DuckDB 2.0.1 improved it). Users can register custom repositories with [`CREATE EXTENSION REPOSITORY`]({% link docs/2.0/extensions/extension_repositories.md %}) and install extensions from them alongside the built-in ones. The framework relies on cryptographic signatures to verify that extensions come from a trusted publisher.

Previously, extending DuckDB meant either contributing to the core repository or submitting to the community extensions repository. Now you can publish your own repository, giving you full control over versioning, releases, and distribution of your extensions directly to your users.

## What You Need to Publish a Repository

A custom extension repository consists of three components:

1. **Extension files**: Built binaries organized in a standard directory structure
2. **A key pair**: 2048-bit RSA keys for signing and verifying extensions
3. **A metadata file**: `.well-known/duckdb-extension-repo.json` published from your host

The metadata file is the trust root. It tells users where the repository is and which public keys sign the extensions:

```json
{
    "version": 1,
    "repository_url": "https://extensions.example.org",
    "signature_keys": ["-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----\n"]
}
```

## How Users Install Extensions from Your Repository

**Requirement:** DuckDB 2.0.1 or later. If you're on an earlier version, upgrade using your package manager:

```bash
# macOS (Homebrew)
brew upgrade duckdb

# Or download from duckdb.org/download
```

Once you publish your repository, users can discover and install your extensions in a few simple steps:

```sql
-- Enable custom repositories (once per session)
SET allow_extension_repositories = 'allowed';

-- Register your repository once
CREATE EXTENSION REPOSITORY extensions.example.org;

-- Install any extension from your repository
INSTALL my_extension FROM extensions.example.org;

-- Load and use it
LOAD my_extension FROM extensions.example.org;
SELECT my_extension_function();
```

DuckDB reads `.well-known/duckdb-extension-repo.json` from your host and pins the public keys it finds. This requires that your host has two or more dot-separated labels (a domain, not an IP address) and a valid HTTPS certificate.

## How DuckDB's Own Repository Works

DuckDB's official repository follows the host-based pattern:

```sql
CREATE EXTENSION REPOSITORY duckdb.org;
```

DuckDB reads `https://duckdb.org/.well-known/duckdb-extension-repo.json`, which names `https://extensions.duckdb.org` as the actual repository URL. This separation lets DuckDB control the trust root while serving extensions from a dedicated CDN. The metadata file at the CDN carries the actual signing keys.

## Signing Extensions

Every extension file is signed with your private key. DuckDB verifies the signature when it installs and every time it loads the extension.

The signing process splits the extension file into 1 MiB chunks, hashes each with SHA-256, concatenates the digests, and hashes again. That value is signed with your private key, and the resulting 256-byte signature replaces the last 256 bytes of the extension file.

DuckDB provides scripts to do this:

```bash
# Generate the key pair
openssl genrsa -out signing_key.pem 2048
openssl rsa -in signing_key.pem -pubout -out signing_key.pub

# Compute the hash and sign
./scripts/compute-extension-hash.sh my_ext.unsigned > my_ext.hash
openssl pkeyutl -sign -in my_ext.hash -inkey signing_key.pem -pkeyopt digest:sha256 -out my_ext.sig

# Combine the unsigned extension with the signature
cat my_ext.unsigned my_ext.sig | gzip > repository/v2.0.0/linux_amd64/my_ext.duckdb_extension.gz
```

The public key goes into the metadata file. Publish its fingerprint (the SHA-256 hash of the DER-encoded key) through a secondary channel such as your website, README, or community post. When users register your repository, DuckDB displays this fingerprint. They can verify it matches your announced key to confirm they are pinning the right key.

## Directory Structure

Serve your extensions in the same structure as DuckDB's repositories:

```text
repository/
├── .well-known/
│   └── duckdb-extension-repo.json
└── v2.0.0/
    ├── linux_amd64/
    │   ├── my_ext.duckdb_extension.gz
    │   └── other_ext.duckdb_extension.gz
    └── osx_arm64/
        └── my_ext.duckdb_extension.gz
```

To support [installing specific versions]({% link docs/2.0/extensions/versioning_of_extensions.md %}#installing-a-specific-extension-version), also serve extensions at:

```text
repository/⟨extension_name⟩/⟨extension_version⟩/v⟨duckdb_version⟩/⟨platform⟩/⟨extension_name⟩.duckdb_extension.gz
```

## Getting Started

The [`extension-template` repository](https://github.com/duckdb/extension-template/) is the starting point for building extensions. For setting up the repository itself, the [`extension-repository-template`](https://github.com/duckdb/extension-repository-template) provides the directory structure, scripts for signing and uploading extensions, and a template for the metadata file. The template includes:

* `setup-key.sh` — Generates your RSA key pair and configures it as a GitHub Action secret
* Automated workflows to mirror extensions from DuckDB's official repository and re-sign them with your key
* GitHub Pages setup and deployment

DuckDB also provides utility scripts for computing extension hashes and verifying signatures.

For a working example, see [carlopi's example DuckDB extension repository](https://carlopi.github.io/example-duckdb-extension-repository/), which demonstrates a complete setup with signing, hosting, and documentation.

## Managing Repositories

Once registered, extension repositories are stored persistently in `~/.duckdb/extension_repositories/`. You can list all registered repositories using:

```sql
FROM duckdb_extension_repositories();
```

To remove a repository, use `DROP EXTENSION REPOSITORY`:

```sql
DROP EXTENSION REPOSITORY extensions.example.org;
```

## Limitations

Currently, extension repositories must be publicly accessible HTTP endpoints. DuckDB does not support authentication headers or private repositories. If you need to distribute extensions within a private organization, you can use a private endpoint that your team has access to, but DuckDB itself cannot authenticate requests.

Support for authenticated private repositories is planned for a future release. If this is important for your use case, consider sharing your feedback on [GitHub](https://github.com/duckdb/duckdb/discussions) or [Discord](https://discord.gg/vukK4xp7Rd).

## Troubleshooting

* **Version mismatch errors:** The most common issue is building extensions with a different DuckDB version than the one where they will be installed. Extensions contain version information and will reject installation if versions do not match. Always build your extensions with the same DuckDB version you're targeting.

* **Signature verification failures:** This typically indicates the extension file was corrupted during download or the signing key in your metadata file does not match the key used to sign the extension. Verify that your metadata file contains the correct public key and that your files are being served over HTTPS.

## Further Reading

* [DuckDB Extension Documentation]({% link docs/2.0/extensions/overview.md %}) — Overview of DuckDB's extension system
* [Extension Repositories Documentation]({% link docs/2.0/extensions/extension_repositories.md %}) — Detailed guide to registering and using custom repositories
* [Extension Template](https://github.com/duckdb/extension-template) — Repository template for building extensions
* [Extension Repository Template](https://github.com/duckdb/extension-repository-template) — Repository template for hosting extensions
* [Extension Versioning]({% link docs/2.0/extensions/versioning_of_extensions.md %}) — Managing multiple extension versions
