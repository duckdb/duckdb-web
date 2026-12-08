---
layout: post
title: "Third-Party Extension Repositories for DuckDB"
authors:
  - Carlo Piovesan
  - Roland Bouman
  - Geertjan Wielenga
thumb: "/images/blog/thumbs/custom-extension-repositories.svg"
image: "/images/blog/thumbs/custom-extension-repositories.png"
excerpt: "DuckDB 2.0 lets third parties publish custom extension repositories to provide signed extensions to DuckDB users. Users can register these repositories using CREATE EXTENSION REPOSITORY to install the extensions they provide. Custom extension repositories can be served from HTTPS, HTTP, S3, or local paths."
tag: release
---

DuckDB 2.0 added the ability to publish your [third-party extension repositories](https://github.com/duckdb/duckdb/pull/24777). DuckDB 2.0.1 [improved host-based registration and management](https://github.com/duckdb/duckdb/pull/28719). In addition to installing extensions from built-in repositories, users can now register custom extension repositories with the [`CREATE EXTENSION REPOSITORY`]({% link docs/2.0/extensions/extension_repositories.md %}) statement. The framework relies on cryptographic signatures to verify that extensions come from a trusted publisher.

Prior to the custom extension repository feature, third parties either had to contribute their extensions to the DuckDB core repository, or the community extensions repository. With the custom extension repository feature, third parties now have full control over versioning, releases, and distribution of the extensions they offer to their users.

## When to Publish Your Own Repository

Publishing a third-party extension repository is best suited for:

* **Domain-specific extensions**: Extensions that add capabilities relevant to a specific industry, company, or use case (e.g., a financial institution publishing extensions for derivatives pricing)
* **Commercial extensions**: Extensions a third party wants to distribute as a product using a specific label or branding (e.g., a company called "MyBusiness" can distribute its "cooldatatools" brand of DuckDB extensions from a custom repository at cooldatatools.mybusiness.com)
* **Internal tools**: Extensions that provide integrations or macros specific to your organization's workflow
* **Independent open-source projects**: Extensions developed outside the core DuckDB repository

For single improvements or bug fixes that benefit the broader community, contributing to the core DuckDB repository or the community extensions is usually the better choice. For integrations with third-party services, consider checking if a community extension already exists before publishing your own.

## Architecture Overview

Here's how a custom extension repository works:

<svg viewBox="0 0 1000 700" xmlns="http://www.w3.org/2000/svg" style="max-width: 100%; height: auto; margin: 20px 0;">
  <!-- Define styles -->
  <defs>
    <style>
      .box { fill: #f8f9fa; stroke: #333; stroke-width: 2; }
      .box-trust { fill: #fff3cd; stroke: #ff9800; stroke-width: 2; }
      .box-ext { fill: #e8f5e9; stroke: #4caf50; stroke-width: 2; }
      .box-duckdb { fill: #e3f2fd; stroke: #2196f3; stroke-width: 2; }
      .label { font-family: monospace; font-size: 13px; fill: #333; }
      .title { font-family: system-ui; font-size: 16px; font-weight: bold; fill: #333; }
      .arrow { stroke: #666; stroke-width: 2; fill: none; marker-end: url(#arrowhead); }
      .arrow-label { font-family: system-ui; font-size: 12px; fill: #666; }
    </style>
    <marker id="arrowhead" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto">
      <polygon points="0 0, 10 3, 0 6" fill="#666" />
    </marker>
  </defs>

  <!-- DuckDB Instance -->
  <rect class="box-duckdb" x="150" y="20" width="700" height="100" rx="8"/>
  <text class="title" x="500" y="50" text-anchor="middle">1️⃣ Your DuckDB Instance</text>
  <text class="label" x="170" y="80">CREATE EXTENSION REPOSITORY myhost.com;</text>
  <text class="label" x="170" y="105">INSTALL my_extension FROM myhost.com;</text>

  <!-- Arrow down -->
  <path class="arrow" d="M 500 120 L 500 170"/>
  <text class="arrow-label" x="520" y="150">Fetches metadata &amp; keys</text>

  <!-- Trust Root / Metadata Host -->
  <rect class="box-trust" x="100" y="170" width="800" height="130" rx="8"/>
  <text class="title" x="500" y="200" text-anchor="middle">2️⃣ Your Host: myhost.com (Trust Root)</text>
  <text class="label" x="130" y="230">.well-known/duckdb-extension-repo.json</text>
  <rect class="box" x="130" y="240" width="740" height="50" rx="4"/>
  <text class="label" x="150" y="260">"version": 1, "repository_url": "https://ext.myhost.com",</text>
  <text class="label" x="150" y="280">"signature_keys": ["-----BEGIN PUBLIC KEY-----..."]</text>

  <!-- Arrow down -->
  <path class="arrow" d="M 500 300 L 500 350"/>
  <text class="arrow-label" x="520" y="330">Points to repository</text>

  <!-- Extension Repository -->
  <rect class="box-ext" x="50" y="350" width="900" height="300" rx="8"/>
  <text class="title" x="500" y="380" text-anchor="middle">3️⃣ Extension Repository: https://ext.myhost.com</text>
  
  <!-- Metadata in repo -->
  <rect class="box" x="80" y="400" width="840" height="40" rx="4"/>
  <text class="label" x="100" y="425">.well-known/duckdb-extension-repo.json (with signature keys)</text>

  <!-- Extensions by version and platform -->
  <text class="title" x="500" y="470" text-anchor="middle" font-size="14">Extensions by Version &amp; Platform</text>
  
  <!-- v2.0.1 column -->
  <text class="label" x="150" y="505" font-weight="bold">v2.0.1/</text>
  <rect class="box" x="140" y="515" width="280" height="110" rx="4"/>
  <text class="label" x="160" y="540">osx_arm64/</text>
  <text class="label" x="180" y="560">my_ext.duckdb_extension ✓</text>
  <text class="label" x="160" y="580">osx_amd64/</text>
  <text class="label" x="180" y="600">my_ext.duckdb_extension ✓</text>
  <text class="label" x="160" y="620">linux_amd64/</text>
  <text class="label" x="180" y="640">my_ext.duckdb_extension ✓</text>
  
  <!-- v2.0.0 column -->
  <text class="label" x="480" y="505" font-weight="bold">v2.0.0/</text>
  <rect class="box" x="470" y="515" width="280" height="110" rx="4"/>
  <text class="label" x="490" y="540">osx_arm64/</text>
  <text class="label" x="510" y="560">my_ext.duckdb_extension ✓</text>
  <text class="label" x="490" y="580">osx_amd64/</text>
  <text class="label" x="510" y="600">my_ext.duckdb_extension ✓</text>
  <text class="label" x="490" y="620">linux_amd64/</text>
  <text class="label" x="510" y="640">my_ext.duckdb_extension ✓</text>

  <!-- Note about signatures -->
  <text class="arrow-label" x="130" y="675">All extensions cryptographically signed with your private key</text>
</svg>

**Verification Flow:**

1. `CREATE EXTENSION REPOSITORY myhost.com` → DuckDB fetches `.well-known/duckdb-extension-repo.json` from myhost.com and **pins the public keys locally**
2. `INSTALL my_extension FROM myhost.com` → DuckDB fetches the extension from the repository URL defined by the repository_url key in duckdb-extension-repo.json, **verifies the signature** against pinned keys, and installs only if valid
3. `LOAD my_extension FROM myhost.com` → DuckDB **re-verifies the signature** every time the extension loads

## What You Need to Publish a Repository

A custom extension repository consists of three components:

1. **Extension files**: Built binaries organized in a standard directory structure
2. **A key pair**: 2048-bit RSA keys for signing and verifying extensions
3. **A metadata file**: `.well-known/duckdb-extension-repo.json` served from your host, which may point to a separate extension host (allowing for a single redirect)

The metadata file is the **trust root**. It tells DuckDB which endpoint serves the extensions and which public keys were used to sign them:

```json
{
    "version": 1,
    "repository_url": "https://extensions.example.org",
    "signature_keys": ["-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----\n"]
}
```

Each field has a specific purpose:
* `version`: Format version (currently 1)
* `repository_url`: The HTTPS endpoint where extension files are served
* `signature_keys`: Array of public RSA keys used to sign extensions in this repository

## How Users Install Extensions from Your Repository

**Requirement:** DuckDB 2.0.1 or later. See [duckdb.org/download](https://duckdb.org/download) for installation instructions, or use `curl https://install.duckdb.org | bash`.

Once you publish your repository, users can install and load your extensions in a few simple steps:

```sql
-- Register your repository once
CREATE EXTENSION REPOSITORY extensions.example.org;

-- Install any extension from your repository
INSTALL my_extension FROM extensions.example.org;

-- Load and use it
LOAD my_extension FROM extensions.example.org;
SELECT my_extension_function();
```

When you execute `CREATE EXTENSION REPOSITORY extensions.example.org`, DuckDB fetches `.well-known/duckdb-extension-repo.json` from that host and pins the public keys it finds. The signatures of all extensions are verified on `INSTALL` and every time the extension is `LOAD`ed. This requires that your host has two or more dot-separated labels (a domain, not an IP address) and a valid HTTPS certificate.

## How DuckDB's Own Repository Works

DuckDB's official extension repository uses the **host-based approach**: you register a repository by hostname, and DuckDB fetches the metadata file from that hostname's `.well-known/` directory:

```sql
CREATE EXTENSION REPOSITORY duckdb.org;
```

This command tells DuckDB to fetch `https://duckdb.org/.well-known/duckdb-extension-repo.json`. That metadata file specifies that extension files are served from `https://extensions.duckdb.org`. This separation means the trust root (public keys) is pinned from one host (duckdb.org), but extension files are fetched from another (the dedicated CDN at `https://extensions.duckdb.org`).

## Trust Model and Security

When you register a repository with `CREATE EXTENSION REPOSITORY myhost.com`, here's what DuckDB verifies:

1. DuckDB fetches `.well-known/duckdb-extension-repo.json` from `https://myhost.com/`
2. It extracts the public keys from that file and pins them in `~/.duckdb/extension_repositories/`
3. When you install an extension, DuckDB verifies that the extension's signature matches one of the pinned keys

**The trust boundary is the hostname**: DuckDB trusts that the third party that owns `myhost.com` has signed the extensions it hosts from its extension repository. If the domain is compromised, an attacker could serve malicious extensions. This is why it's critical that the third party:

* Publish your fingerprints independently (blog post, README, social media, etc.)
* Use HTTPS with a valid certificate
* Keep your signing keys secure (never commit to Git, use GitHub Action secrets)

Users that want to install extensions from a third party's custom extension repository should register it and verify the displayed fingerprints match those published by the third party independently (e.g., on their website or README). A match means the extensions are genuinely from that third party. If an attacker gained control over the third party's host to serve compromised extensions, the fingerprints wouldn't match, alerting users not to trust that host. This verification works under the assumption the third party published its fingerprints through an independent, uncompromised channel.

## Signing Extensions

As an extension author, you must sign each extension binary with your private key. DuckDB verifies the signature whenever the extension is installed or loaded.

To sign your extensions, you need a key pair and the signing scripts from the [DuckDB repository](https://github.com/duckdb/duckdb/tree/main/scripts):

```bash
# Generate your RSA key pair
openssl genrsa -out signing_key.pem 2048
openssl rsa -in signing_key.pem -pubout -out signing_key.pub

# Compute the hash and sign your extension
[./scripts/compute-extension-hash.sh](https://github.com/duckdb/duckdb/blob/main/scripts/compute-extension-hash.sh) my_ext.unsigned > my_ext.hash
openssl pkeyutl -sign -in my_ext.hash -inkey signing_key.pem -pkeyopt digest:sha256 -out my_ext.sig

# Combine the extension with its signature and compress
cat my_ext.unsigned my_ext.sig | gzip > repository/v2.0.0/linux_amd64/my_ext.duckdb_extension.gz
```

(You'll need to sign for each platform separately; see [Directory Structure](#directory-structure) for details.)

Technically, the signing process splits the extension file into 1 MiB chunks, hashes each with SHA-256, concatenates the digests, and hashes again. This combined hash is then signed with your private key. The resulting 256-byte signature is appended to the extension file.

### Publishing Your Fingerprint

Publish your public key's fingerprint through a secondary channel (your website, README, or GitHub) so users can verify they're pinning the correct key. The fingerprint is the SHA-256 hash of your DER-encoded public key, prefixed with `sha256:`:

```bash
openssl pkey -pubin -in signing_key.pub -outform DER | openssl dgst -sha256 -r
```

When users register your repository with `CREATE EXTENSION REPOSITORY`, DuckDB displays the `key_fingerprints` from your metadata file. They should verify this matches the fingerprint you published independently. If your repository is ever compromised, the fingerprints displayed in DuckDB will not match what you published, alerting users to the compromise.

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

The [`extension-template` repository](https://github.com/duckdb/extension-template/) is the starting point for building extensions. For setting up the repository infrastructure, the [`extension-repository-template`](https://github.com/duckdb/extension-repository-template) provides:

* Directory structure for organizing extensions by version and platform
* [`.github/scripts/setup-key.sh`](https://github.com/duckdb/extension-repository-template/blob/main/.github/scripts/setup-key.sh) — Generates your RSA key pair and configures it as a GitHub Action secret
* Automated GitHub Actions workflows to mirror extensions from DuckDB's official repository and re-sign them with your key
* GitHub Pages deployment configuration
* Template metadata file (`.well-known/duckdb-extension-repo.json`)

For a complete working example with all scripts visible, see [carlopi's example DuckDB extension repository on GitHub](https://github.com/carlopi/carlopi-extension-repository), which demonstrates signing, hosting, and documentation.

## Managing Repositories

Once registered, extension repositories are stored persistently in `~/.duckdb/extension_repositories/`. You can list currently registered repositories using:

```sql
FROM duckdb_extension_repositories();
```

To remove a repository, use `DROP EXTENSION REPOSITORY`:

```sql
DROP EXTENSION REPOSITORY extensions.example.org;
```

## Limitations

Currently, host-based extension repositories must be served from public HTTPS endpoints. DuckDB does not support authentication headers, so it cannot fetch extensions from endpoints that require authorization.

If you need to distribute extensions within your organization without exposing them to the public internet, you can host the repository on your organization's intranet — DuckDB will fetch from it as long as it's accessible to your machines and serves HTTPS with a valid certificate.

Support for authenticated private repositories (where DuckDB can present credentials) is planned for a future release. If this is important for your use case, please share your feedback on [GitHub](https://github.com/duckdb/duckdb/discussions) or [Discord](https://discord.gg/vukK4xp7Rd).

## Troubleshooting

* **Version mismatch errors:** The most common issue is building extensions with a different DuckDB version than the one where they will be installed. Extensions contain version information and will reject installation if versions do not match. Consider building extensions for the range of DuckDB versions you're targeting.

* **Signature verification failures:** This typically indicates the extension file was corrupted during download or the signing key in your metadata file does not match the key used to sign the extension. Verify that your metadata file contains the correct public key and that your files are being served over HTTPS.

## Further Reading

* [DuckDB Extension Documentation]({% link docs/2.0/extensions/overview.md %}) — Overview of DuckDB's extension system
* [Extension Repositories Documentation]({% link docs/2.0/extensions/extension_repositories.md %}) — Detailed guide to registering and using custom repositories
* [Extension Template](https://github.com/duckdb/extension-template) — Repository template for building extensions
* [Extension Repository Template](https://github.com/duckdb/extension-repository-template) — Repository template for hosting extensions
* [Extension Versioning]({% link docs/2.0/extensions/versioning_of_extensions.md %}) — Managing multiple extension versions
