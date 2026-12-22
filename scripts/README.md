# DuckDB-Web scripts

## `check-links.sh`

Checks the internal links on the docs pages of one version folder: does the linked page exist, and does the linked anchor exist on it. Anchors are those of headings, explicit kramdown ids (`{#id}`, `{: #id}`) and HTML `id`/`name` attributes.

```batch
./scripts/check-links.sh docs/2.0
./scripts/check-links.sh docs/2.0 docs/2.0/sql/constraints.md
```

It prints the broken links as a tab-separated table and a summary line on stderr, and exits with 1 if any link is broken. Use `--all` to list every link. The header of the script describes the output and the known limits.

`list-pages.sh` lists the pages of a docs folder with their headings and anchors; `check-links.sh` uses it. The `.awk` files hold the functions both share.

The [Anchor Check workflow](../.github/workflows/anchor-check.yml) runs `check-links.sh docs/2.0` every day and writes the result to the job summary.

## `generate_all_docs.sh`

### Prerequisites

Install the NodeJS and Python dependencies in the `duckdb-web` directory:

```batch
npm install
pip install -r requirements.txt
```

### Using the DuckDB Preview Version

Download the [Preview Version](https://duckdb.org/install/preview), extract the `duckdb` file and move it to the directory expected by the scripts:

```batch
mkdir -p build/release
mv duckdb build/release
```

Run the script as follows:

```batch
./scripts/generate_all_docs.sh <path_to_duckdb_directory>
```

### Using DuckDB `main`

Build DuckDB and install the in-tree extensions.

Go to the DuckDB directory and run:

```batch
GEN=ninja EXTENSION_CONFIGS=".github/config/in_tree_extensions.cmake" make
cd build/release/extension/
for EXTENSION in *; do
    ../duckdb -c "INSTALL '${EXTENSION}/${EXTENSION}.duckdb_extension';"
done
```

Run the script as follows:

```batch
./scripts/generate_all_docs.sh <path_to_duckdb_source_directory>
```

For a detailed guide on how to disable/enable extensions during build, see [Building and Installing Extensions from Source](https://duckdb.org/dev/building#building-and-installing-extensions-from-source).
