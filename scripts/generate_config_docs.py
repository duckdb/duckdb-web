import os
import sys
import re
import csv
import json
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

# ---------------------------------------------------------------------------
# Settings pages of extensions
#
# Prototype: the generated settings overview of extension pages.
#
# To be merged into scripts/generate_config_docs.py. Run after the core part,
# with the same binary:
#
#     python3 scripts/generate_config_docs.py /path/to/duckdb [docs/<version>]
#
# Pages are listed in scripts/config_pages/<version>.csv:
#
#     page,extension,repository
#     docs/2.0/extensions/thirdparty_extensions/aws/athena/settings.md,athena,aws.amazon.com
#
# repository is empty for extensions from the default repository. Each page
# holds the overview between the two marker comments below; everything outside
# them is written by hand. A page without the markers is an error: they are
# put in place once, by hand.
#
# The settings of an extension are those that duckdb_settings() reports after
# LOAD and not before, in a process that has loaded the extensions it depends
# on first. Its dependencies are the extensions that LOAD loads along with it
# (a first run finds them), so their settings are not counted. Debug settings
# are left out with the same rule as on the configuration page: flagged as
# debug settings, or with "debug" in their name or description. Settings
# whose description says "testing-only" are left out as well. The ones that
# only the second part catches are reported, as their flag is missing.

START = '<!-- Start of section generated by scripts/generate_config_docs.py; edit the extension\'s setting descriptions instead -->'
END = '<!-- End of section generated by scripts/generate_config_docs.py -->'

# Each setting has a prose section below the overview, headed ### `<name>`
# or #### `<name>` (the level depends on the page: settings may be grouped
# under topic headings, or sit in a ## Settings section of a single-page
# extension). The section ends at the next heading of the same or a higher
# level. It starts with a generated block, directly below the heading: the
# setting's full description, its type, its default and the anchors of its
# aliases. Everything after the block (more explanation, examples, links) is
# written by hand.
SECTION_START = '<!-- Start of setting description generated by scripts/generate_config_docs.py; edit the extension\'s setting description instead -->'
SECTION_END = '<!-- End of setting description -->'


# Integer settings whose value is a number of bytes get the size in words
# after the default in their section, e.g. `8388608` (8 MiB). A setting
# counts as a byte setting when its name ends in _bytes or its description
# speaks of bytes; BYTE_SETTINGS adds the ones neither rule finds.
BYTE_SETTINGS = {'azure_read_buffer_size'}

# Defaults that depend on the machine the generator runs on, as the
# configuration page has for threads. Written as text, not as a value.
DEFAULT_OVERRIDES = {
    'mysql_pool_size': '1.5 × # CPU cores (min. 4, max. 32)',
    'pg_connection_limit': '1.5 × # CPU cores (min. 4, max. 32)',
    'pg_pool_max_connections': '1.5 × # CPU cores (min. 4, max. 32)',
}


def default_value(s):
    """The default as shown on the page: an override text, `true`/`false`
    for a BOOLEAN setting registered with 1 or 0, or the value in a code span;
    None when the setting has no default."""
    if s['name'] in DEFAULT_OVERRIDES:
        return DEFAULT_OVERRIDES[s['name']]
    value = s['value']
    if value in ('', None):
        return None
    if s['input_type'] == 'BOOLEAN' and value in ('0', '1'):
        value = 'true' if value == '1' else 'false'
    return f'`{value}`'


INTEGER_TYPES = {
    'TINYINT',
    'SMALLINT',
    'INTEGER',
    'BIGINT',
    'UTINYINT',
    'USMALLINT',
    'UINTEGER',
    'UBIGINT',
}


def is_byte_setting(s):
    if s['input_type'] not in INTEGER_TYPES:
        return False
    return (
        s['name'] in BYTE_SETTINGS
        or s['name'].endswith('_bytes')
        or re.search(r'\bbytes?\b', s['description'], re.I) is not None
    )


def size_in_words(value):
    """'8388608' -> '8 MiB', '8000000' -> '8 MB'; None if the value is not a
    whole number of one of these units."""
    try:
        n = int(value)
    except (TypeError, ValueError):
        return None
    if n <= 0:
        return None
    for base, units in (
        (1024, ['KiB', 'MiB', 'GiB', 'TiB']),
        (1000, ['kB', 'MB', 'GB', 'TB']),
    ):
        best = None
        for i, unit in enumerate(units, 1):
            if n % base**i == 0:
                best = f'{n // base**i} {unit}'
        if best:
            return best
    return None


# The overview shows the first sentence of a description; the section shows
# all of it. The first sentence ends at the earliest of:
#  - a period, question mark or exclamation mark followed by a space and an
#    upper-case letter, a digit, a quote or a backtick, or at the end of the
#    text (abbreviations such as e.g. excepted);
#  - a semicolon followed by a space;
#  - a colon followed by a space, when at least COLON_MIN_WORDS words come
#    before it and the last of them does not introduce a list ("one of:").
# Text inside parentheses or quotes is never cut ("(default: true)"). A colon
# without a space after it is part of a name (athena:GetQueryExecution).
ABBREVIATIONS = ('e.g.', 'i.e.', 'etc.', 'vs.', 'approx.', 'max.', 'min.')
COLON_MIN_WORDS = 4
LIST_WORDS = {'of', 'are', 'is', 'include', 'includes', 'values', 'either', 'following'}
QUOTED = re.compile(r"(?<!\w)(['\"`])[^'\"`]*?\1(?!\w)")
BOUNDARY = re.compile(r"[.!?](?=\s+[A-Z0-9`'\"]|\s*$)|[;:](?=\s)")


def mask_nested(text):
    """The text with everything inside parentheses and quotes replaced by
    spaces, so that its punctuation is not seen as a sentence boundary. An
    opening quote follows a non-word character and a closing quote is not
    followed by one, so the apostrophe in "fragment's" is no quote."""
    chars, depth = list(text), 0
    for i, c in enumerate(text):
        if c == '(':
            depth += 1
        elif c == ')' and depth:
            depth -= 1
            continue
        if depth:
            chars[i] = ' '
    masked = ''.join(chars)
    for m in QUOTED.finditer(masked):
        inner = m.end() - m.start() - 2
        masked = masked[: m.start() + 1] + ' ' * inner + masked[m.end() - 1 :]
    return masked


def first_sentence(text):
    for m in BOUNDARY.finditer(mask_nested(text)):
        mark = m.group(0)
        if mark in '.!?':
            if text[: m.end()].lower().endswith(ABBREVIATIONS):
                continue
            # an ellipsis ("CREATE TABLE ... WITH") ends no sentence
            if text[: m.end()].endswith('..'):
                continue
            return text[: m.end()].strip()
        head = text[: m.start()].strip()
        if mark == ':':
            words = head.split()
            if (
                len(words) < COLON_MIN_WORDS
                or words[-1].lower().strip(',') in LIST_WORDS
            ):
                continue
        return head
    return text.strip()


def section_facts(s, description):
    default = default_value(s)
    if default is None:
        default = 'empty'
    elif s['name'] not in DEFAULT_OVERRIDES:
        size = size_in_words(s['value']) if is_byte_setting(s) else None
        if size:
            default += f' ({size})'
    if s['deprecated']:
        description = 'Deprecated. ' + description
    facts = f"{description}\n\n* Type: `{s['input_type']}`\n* Default: {default}"
    # the overview links aliases to #<alias>; their anchors are here
    aliases = sorted(s['aliases'] or [])
    if aliases:
        label = 'Alias' if len(aliases) == 1 else 'Aliases'
        facts += f'\n* {label}: ' + ', '.join(
            f'<span id="{a.lower()}"></span>`{a}`' for a in aliases
        )
    return facts


def fill_sections(page, text, settings, keywords):
    """Rewrite the type and default of every setting section; report sections
    and settings that do not match up. A section without its comments is an
    error: they are put in place by hand when the section is written. Only
    the text after the overview is searched, so that headings elsewhere on
    the page (functions of a single-page extension) are not taken for
    settings."""
    by_name = {s['name'].lower(): s for s in settings}
    heading = re.compile(r'^(#{3,4}) `(' + NAME_RE + r')`[ \t]*$', re.M)
    out, pos, seen = [], 0, set()
    for m in heading.finditer(text, text.index(END)):
        level, setting = len(m.group(1)), m.group(2)
        name = setting.lower()
        if name not in by_name:
            print(
                f'{page}: section for `{setting}`, which is not a setting of the extension'
            )
            continue
        if name in seen:
            print(f'{page}: more than one section for `{setting}`')
            sys.exit(1)
        seen.add(name)
        next_heading = re.compile(r'^#{1,%d} ' % level, re.M)
        n = next_heading.search(text, m.end())
        end = n.start() if n else len(text)
        body = text[m.end() : end]
        if (
            body.count(SECTION_START) != 1
            or body.count(SECTION_END) != 1
            or body.index(SECTION_START) > body.index(SECTION_END)
        ):
            print(
                f'{page}: section `{setting}` needs one pair of the setting-description comments'
            )
            sys.exit(1)
        if body.lstrip('\n').index(SECTION_START) != 0:
            print(
                f'{page}: in section `{setting}`, the setting-description comments must come right below the heading'
            )
            sys.exit(1)
        a = m.end() + body.index(SECTION_START) + len(SECTION_START)
        b = m.end() + body.index(SECTION_END)
        out.append(text[pos:a])
        s = by_name[name]
        out.append('\n' + section_facts(s, describe(s['description'], keywords)) + '\n')
        pos = b
    out.append(text[pos:])
    for name in sorted(set(by_name) - seen):
        print(
            f'{page}: no section for `{by_name[name]["name"]}`; its overview link has no target'
        )
    return ''.join(out)


NAME_RE = r'[A-Za-z_][A-Za-z0-9_]*'


def run(db_path, sql):
    res = subprocess.run(
        [db_path, '-init', os.devnull, '-batch', '-bail', '-json'],
        input=sql.encode('utf8'),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    out = res.stdout.decode('utf8').strip()
    err = res.stderr.decode('utf8').strip()
    if res.returncode != 0 or err:
        print('Failed to run:\n' + sql)
        print(out)
        print(err)
        sys.exit(1)
    # -json prints one array per result-producing statement; the last is ours
    arrays = [a for a in re.split(r'(?m)^(?=\[)', out) if a.strip()]
    return json.loads(arrays[-1]) if arrays else []


def load_statements(extension, repository):
    if repository:
        return f'INSTALL {extension} FROM {repository};\nLOAD {extension} FROM {repository};\n'
    return f'INSTALL {extension};\nLOAD {extension};\n'


def check_repository(db_path, repository):
    # The generator does not register repositories: CREATE EXTENSION
    # REPOSITORY needs the network and persists in the user's configuration.
    if not re.fullmatch(r'[a-z0-9.-]+', repository):
        print('Invalid repository: ' + repository)
        sys.exit(1)
    found = run(
        db_path,
        f"SELECT repository_name FROM duckdb_extension_repositories() WHERE repository_name = '{repository}';\n",
    )
    if not found:
        print(
            f'The extension repository {repository} is not registered. Register it once with:'
        )
        print(f'    CREATE EXTENSION REPOSITORY {repository};')
        sys.exit(1)


def extension_settings(db_path, extension, repository):
    if repository:
        check_repository(db_path, repository)
    loaded_sql = (
        'SELECT extension_name FROM duckdb_extensions() WHERE loaded ORDER BY 1;\n'
    )
    before = {r['extension_name'] for r in run(db_path, loaded_sql)}
    after = run(db_path, load_statements(extension, repository) + loaded_sql)
    deps = sorted(r['extension_name'] for r in after)
    deps = [d for d in deps if d not in before and d != extension]
    sql = ''.join(f'LOAD {d};\n' for d in deps)
    sql += (
        'CREATE TABLE before AS SELECT name FROM duckdb_settings(include_all = true);\n'
    )
    sql += load_statements(extension, repository)
    sql += '''
SELECT name, description, input_type, value, aliases,
    name IN (SELECT name FROM duckdb_settings(deprecated = true)) AS deprecated,
    name ILIKE '%debug%' OR description ILIKE '%debug%' OR description ILIKE '%testing-only%'
        AS debug_in_text
FROM duckdb_settings(include_all = true)
WHERE name NOT IN (SELECT name FROM before)
  AND name NOT IN (SELECT name FROM duckdb_settings(debug = true))
  AND name NOT IN (SELECT unnest(aliases) FROM duckdb_settings(include_all = true))
ORDER BY name;
'''
    settings, unflagged = [], []
    for s in run(db_path, sql):
        (unflagged if s.pop('debug_in_text') else settings).append(s)
    for s in unflagged:
        print(
            f'{extension}: left out `{s["name"]}`, a debug setting by its name or '
            'description that the extension does not flag as one'
        )
    return deps, settings


# A URL in a description is written as an autolink, <https://...>: a bare URL
# fails markdownlint (MD034). Punctuation at its end belongs to the sentence.
# A URL with a placeholder (https://athena.<region>.amazonaws.com) is no link
# and stays as it is.
BARE_URL = re.compile(r'(?<![<(\w])https?://\S+')


def autolink(m):
    url = m.group(0).rstrip('.,;:!?)\'"')
    if '<' in url or '>' in url or '&lt;' in url:
        return m.group(0)
    return f'<{url}>' + m.group(0)[len(url) :]


def describe(text, keywords):
    text = text.replace('e.g. ', 'e.g., ').replace('<', '&lt;')
    text = BARE_URL.sub(autolink, text)
    # whole words only: a plain replace turns CALL into C`ALL`
    for keyword in keywords:
        text = re.sub(rf'(?<![\w`]){re.escape(keyword)}(?![\w`])', f'`{keyword}`', text)
    return text


def overview_table(settings, keywords):
    def link(name):
        return f'[`{name}`](#{name.lower()})'

    lines = [
        '| Name | Description | Type | Default value |',
        '|----|--------|--|---|',
    ]
    for s in settings:
        name = link(s['name'])
        aliases = sorted(s['aliases'] or [])
        if aliases:
            label = 'alias' if len(aliases) == 1 else 'aliases'
            name += f' ({label}: ' + ', '.join(link(a) for a in aliases) + ')'
        description = describe(first_sentence(s['description']), keywords)
        if s['deprecated']:
            description = 'Deprecated. ' + description
        default = default_value(s) or ''
        cells = [name, description, f"`{s['input_type']}`", default]
        lines.append('| ' + ' | '.join(c.replace('|', '\\|') for c in cells) + ' |')
    return '\n'.join(lines)


def generate_extension_pages(db_path, docs_dir, root, keywords):
    pages_file = f'{root}/scripts/config_pages/{os.path.basename(docs_dir)}.csv'
    if not os.path.exists(pages_file):
        return
    with open(pages_file, newline='') as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        page, extension, repository = row['page'], row['extension'], row['repository']
        if not page.startswith(docs_dir + '/') or not re.fullmatch(NAME_RE, extension):
            print(f'Invalid line in {pages_file}: {row}')
            sys.exit(1)
        deps, settings = extension_settings(db_path, extension, repository)
        path = f'{root}/{page}'
        with open(path) as f:
            text = f.read()
        if (
            text.count(START) != 1
            or text.count(END) != 1
            or text.index(START) > text.index(END)
        ):
            print(f'{page}: expected one pair of the generated-section comments')
            sys.exit(1)
        head, rest = text.split(START)
        _, tail = rest.split(END)
        text = (
            head
            + START
            + '\n\n'
            + overview_table(settings, keywords)
            + '\n\n'
            + END
            + tail
        )
        text = fill_sections(page, text, settings, keywords)
        with open(path, 'w') as f:
            f.write(text)
        print(
            f'{page}: {len(settings)} settings of {extension} (dependencies: {", ".join(deps) or "none"})'
        )


# The keyword formatting of the core descriptions is not applied to extension
# descriptions: it formats SQL text wrongly (SHOW `ALL` TABLES).
generate_extension_pages(db_path, docs_dir, '.', [])
