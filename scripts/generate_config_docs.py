import os
import sys
import re
import csv
import subprocess


def run_duckdb_script(cmd):
    # we pass /dev/null to the initialization script to skip reading `~/.duckdbrc`
    res = subprocess.run(
        [db_path, "-init", os.devnull],
        input=bytearray(cmd, 'utf8'),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    stdout = res.stdout.decode('utf8').strip()
    stderr = res.stderr.decode('utf8').strip()

    if len(stderr) != 0:
        print("Failed to run command " + cmd)
        print(stdout)
        print(stderr)
        exit(1)

    return stdout


if len(sys.argv) < 2:
    print(
        "Expected usage: python3 scripts/generate_config_docs.py /path/to/duckdb/binary [docs/<version>]"
    )
    exit(1)

db_path = sys.argv[1]
docs_dir = sys.argv[2].rstrip('/') if len(sys.argv) > 2 else 'docs/2.0'
if not re.fullmatch(r'docs/[0-9a-z.]+', docs_dir):
    print("Expected a docs folder such as docs/2.0, got " + docs_dir)
    exit(1)

doc_file = f'{docs_dir}/configuration/overview.md'

# Settings that are new in the docs folder's version get "Available as of
# DuckDB X.Y.Z." The versions are in scripts/config_versions/<version>.csv
# (name,since); a docs folder without such a file gets no notes.
versions_file = f'scripts/config_versions/{os.path.basename(docs_dir)}.csv'
versions = []
if os.path.exists(versions_file):
    with open(versions_file, newline='') as f:
        for row in csv.DictReader(f):
            if not re.fullmatch(r'[A-Za-z0-9_]+', row['name']) or not re.fullmatch(
                r'[0-9]+\.[0-9]+\.[0-9]+', row['since']
            ):
                print(f"Invalid line in {versions_file}: {row}")
                exit(1)
            versions.append((row['name'], row['since']))

if versions:
    versions_table = (
        'CREATE TABLE versions AS SELECT * FROM (VALUES '
        + ', '.join(f"('{name}', '{since}')" for name, since in versions)
        + ') v(name, since);'
    )
else:
    versions_table = 'CREATE TABLE versions (name VARCHAR, since VARCHAR);'

keywords = [
    'STANDARD',
    'DETAILED',
    'ALL',
    'OPTIMIZED_ONLY',
    'PHYSICAL_ONLY',
    'JSON',
    'QUERY_TREE',
    'ASC',
    'DESC',
    'NULLS_FIRST',
    'NULLS_LAST',
    'AUTOMATIC',
    'READ_ONLY',
    'READ_WRITE',
    'PARTITION_BY',
]

# '<' would start an HTML tag in the Markdown table ('<custom>' in logging_sink)
description_replacement = "description.replace('e.g. ', 'e.g., ').replace('<', '&lt;')"
for keyword in keywords:
    description_replacement += f".replace('{keyword}', '`{keyword}`')"

# duckdb_settings() returns each alias as a row of its own, a copy of its
# setting's row; only the setting's row lists its aliases. The alias rows are
# dropped and the aliases are written in the Name cell of their setting:
#   <span id="max_memory"></span>`max_memory` (alias: <span id="memory_limit"></span>`memory_limit`)
# Every name gets an anchor: its lowercase name.
script = f'''
.mode markdown
INSTALL httpfs;
LOAD httpfs;
CREATE MACRO surround_with_backticks(str) AS '`' || str || '`';
CREATE MACRO name_with_anchor(str) AS '<span id="' || lower(str) || '"></span>' || surround_with_backticks(str);
{versions_table}
CREATE TABLE all_settings AS
    SELECT *, false AS is_deprecated FROM duckdb_settings()
    UNION ALL
    SELECT *, true AS is_deprecated FROM duckdb_settings(deprecated = true);
CREATE TABLE configurations AS
WITH settings AS (
    SELECT
        s.*,
        list_sort(coalesce(s.aliases, [])) AS alias_list,
        {description_replacement} AS replaced_description,
        v.since
    FROM all_settings s
    LEFT JOIN versions v ON v.name = s.name
    WHERE s.name NOT IN (SELECT unnest(aliases) FROM all_settings)
      AND s.name NOT LIKE '%debug%' AND s.description NOT ILIKE '%debug%'
)
SELECT
    name AS sort_name,
    name_with_anchor(name) || CASE
        WHEN len(alias_list) = 0 THEN ''
        ELSE ' (' || CASE WHEN len(alias_list) = 1 THEN 'alias' ELSE 'aliases' END || ': '
            || array_to_string([name_with_anchor(a) FOR a IN alias_list], ', ') || ')'
        END AS Name,
    CASE
        WHEN since IS NULL THEN replaced_description
        ELSE replaced_description
            || CASE WHEN replaced_description LIKE '%.' THEN '' ELSE '.' END
            || ' Available as of DuckDB ' || since || '.'
        END AS Description,
    surround_with_backticks(input_type) AS "Type",
    CASE
        WHEN value = ''
        THEN ''
        WHEN name = 'enable_progress_bar'
        THEN '`false` (`true` in the CLI)'
        WHEN name='memory_limit' OR name='max_memory'
        THEN '80% of RAM'
        WHEN name='secret_directory'
        THEN '`' || regexp_replace(value, '/(home|Users)/[a-z][-a-z0-9_]*/', '~/') || '`'
        WHEN name='threads' OR name='worker_threads'
        THEN '# CPU cores'
        WHEN name='async_threads'
        THEN '4 × # CPU cores (max. 256)'
        WHEN name='http_client_pool_capacity'
        THEN 'Derived automatically (max. 256)'
        WHEN name='TimeZone'
        THEN 'System (locale) timezone'
        WHEN name='Calendar'
        THEN 'System (locale) calendar'
        WHEN name='enable_logging'
        THEN '`false` (`true` in the CLI)'
        WHEN name='logging_level'
        THEN '`INFO` (`WARNING` in the CLI)'
        WHEN name='logging_storage' OR name='logging_sink'
        THEN '`memory` (`shell_log_sink` in the CLI)'
        WHEN lower(value) IN ('null', 'nulls_last', 'asc', 'desc')
        THEN surround_with_backticks(upper(value))
        WHEN name='temp_directory'
        THEN '`⟨database_name⟩.tmp` or `.tmp` (in in-memory mode)'
        ELSE surround_with_backticks(value) END AS "Default value",
    scope AS "Scope",
    is_deprecated
FROM settings
;
'''

get_global_flags = '''
SELECT Name, Description, "Type", "Default value"
FROM configurations
WHERE Scope = 'GLOBAL' AND NOT is_deprecated
ORDER BY sort_name;
'''

get_local_flags = '''
SELECT Name, Description, "Type", "Default value"
FROM configurations
WHERE Scope = 'LOCAL' AND NOT is_deprecated
ORDER BY sort_name;
'''

get_deprecated_flags = '''
SELECT Name, Description, "Type", "Default value", Scope
FROM configurations
WHERE is_deprecated
ORDER BY sort_name;
'''

# A setting in the versions file that the binary does not report is an error:
# the file and the binary are for different versions.
get_unknown_versions = '''
.mode list
.headers off
SELECT name FROM versions WHERE name NOT IN (SELECT sort_name FROM configurations) ORDER BY name;
'''

unknown_versions = run_duckdb_script(script + get_unknown_versions)
if unknown_versions:
    print(f"Settings in {versions_file} that the binary does not report:")
    print(unknown_versions)
    exit(1)

global_configuration_flags = run_duckdb_script(script + get_global_flags)

local_configuration_flags = run_duckdb_script(script + get_local_flags)

deprecated_configuration_flags = run_duckdb_script(script + get_deprecated_flags)


def strip_cell_padding(table):
    # newer CLI versions pad Markdown table cells to equal width
    lines = []
    for line in table.split('\n'):
        cells = re.split(r'(?<!\\)\|', line)[1:-1]
        lines.append('| ' + ' | '.join(cell.strip() for cell in cells) + ' |')
    return '\n'.join(lines).replace('| --', '|--').replace('- |', '-|')


global_configuration_flags = strip_cell_padding(global_configuration_flags)
local_configuration_flags = strip_cell_padding(local_configuration_flags)
deprecated_configuration_flags = strip_cell_padding(deprecated_configuration_flags)

option_split = '## Configuration Reference'

with open(doc_file, 'r') as f:
    text = f.read()

if option_split not in text:
    print("Could not find " + option_split)
    exit(1)

text = text.split(option_split)[0]

text += (
    option_split
    + "\n\n<!-- This section is generated by scripts/generate_config_docs.py -->\n\n"
    + "Configuration options come with different default [scopes]({% link "
    + docs_dir
    + "/sql/statements/set.md %}#scopes): `GLOBAL` and `LOCAL`. "
    + "Below is a list of all available configuration options by scope.\n"
)

text += '\n### Global Configuration Options\n\n' + global_configuration_flags + '\n'
text += '\n### Local Configuration Options\n\n' + local_configuration_flags + '\n'
text += (
    '\n### Deprecated Configuration Options\n\n'
    + 'The following configuration options are deprecated and will be removed in a future release.\n\n'
    + deprecated_configuration_flags
    + '\n'
)
text = re.sub(
    r'^\|---*\|---*\|---*\|---*\|$', '|----|--------|--|---|', text, flags=re.MULTILINE
)
text = text.replace('`QUERY_TREE`_OPTIMIZER', '`QUERY_TREE_OPTIMIZER`')

with open(doc_file, 'w+') as f:
    f.write(text)
