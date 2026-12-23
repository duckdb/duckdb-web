---
layout: docu
redirect_from:
- /docs/sql/information_schema
- /docs/sql/meta/information_schema
- /docs/stable/sql/meta/information_schema
- /docs/current/sql/meta/information_schema
- /docs/lts/sql/meta/information_schema
- /docs/preview/sql/meta/information_schema
title: Information Schema
---

The views in the `information_schema` are SQL-standard views that describe the catalog entries of the database. These views can be filtered to obtain information about a specific column or table.
DuckDB's implementation is based on [PostgreSQL's information schema](https://www.postgresql.org/docs/16/infoschema-columns.html).

## Tables

### `character_sets`: Character Sets

The `character_sets` table has one row, for the character set of the database. DuckDB stores text as UTF-8.

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `character_set_catalog` | Currently not implemented – always `NULL`. | `VARCHAR` | `NULL` |
| `character_set_schema` | Currently not implemented – always `NULL`. | `VARCHAR` | `NULL` |
| `character_set_name` | Name of the character set, currently implemented as showing the name of the database encoding. | `VARCHAR` | `'UTF8'` |
| `character_repertoire` | Character repertoire, showing `UCS` if the encoding is `UTF8`, else just the encoding name. | `VARCHAR` | `'UCS'` |
| `form_of_use` | Character encoding form, same as the database encoding. | `VARCHAR` | `'UTF8'` |
| `default_collate_catalog` | Name of the database containing the default collation (always the current database). | `VARCHAR` | `'my_db'` |
| `default_collate_schema` | Name of the schema containing the default collation. | `VARCHAR` | `'pg_catalog'` |
| `default_collate_name` | Name of the default collation. | `VARCHAR` | `'ucs_basic'` |

### `check_constraints`: Check Constraints

The `check_constraints` table lists the [check constraints]({% link docs/2.0/sql/constraints.md %}#check-constraint) and [`NOT NULL` constraints]({% link docs/2.0/sql/constraints.md %}#not-null-constraint) of the tables in all attached databases, one row per constraint, from [`duckdb_constraints()`]({% link docs/2.0/sql/meta/duckdb_table_functions.md %}#duckdb_constraints). A `NOT NULL` constraint is listed as a check of the form `<column> IS NOT NULL`. In DuckDB 2.0.0, a check constraint on more than one column has one row per column.

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `constraint_catalog` | Name of the database that contains the constraint. | `VARCHAR` | `'my_db'` |
| `constraint_schema` | Name of the schema that contains the constraint. | `VARCHAR` | `'main'` |
| `constraint_name` | Name of the constraint. | `VARCHAR` | `'exams_grade_check'` |
| `check_clause` | For a check constraint, the constraint as `CHECK(<expression>)`; for a `NOT NULL` constraint, `<column> IS NOT NULL`. | `VARCHAR` | `'CHECK((grade BETWEEN 1 AND 10))'` |

### `columns`: Columns

The view that describes the catalog information for columns is `information_schema.columns`. It lists the columns present in the database and has the following layout:

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `table_catalog` | Name of the database containing the table. | `VARCHAR` | `'my_db'` |
| `table_schema` | Name of the schema containing the table. | `VARCHAR` | `'main'` |
| `table_name` | Name of the table. | `VARCHAR` | `'widgets'` |
| `column_name` | Name of the column. | `VARCHAR` | `'price'` |
| `ordinal_position` | Ordinal position of the column within the table (count starts at 1). | `INTEGER` | `5` |
| `column_default` | Default expression of the column. | `VARCHAR` | `1.99` |
| `is_nullable` | `YES` if the column is possibly nullable, `NO` if it is known not nullable. | `VARCHAR` | `'YES'` |
| `data_type` | Data type of the column. | `VARCHAR` | `'DECIMAL(18, 2)'` |
| `character_maximum_length` | Always `NULL`: DuckDB does not keep the declared maximum length of a type such as `VARCHAR(255)`. | `INTEGER` | `NULL` |
| `character_octet_length` | Always `NULL`. | `INTEGER` | `NULL` |
| `numeric_precision` | If `data_type` identifies a numeric type, this column contains the (declared or implicit) precision of the type for this column. The precision indicates the number of significant digits. For all other data types, this column is `NULL`. | `INTEGER` | `18` |
| `numeric_precision_radix` | If `data_type` identifies a numeric type, the base in which `numeric_precision` and `numeric_scale` are expressed: `2` for integer and floating-point types, `10` for `DECIMAL`. For all other data types, this column is `NULL`. | `INTEGER` | `10` |
| `numeric_scale` | If `data_type` identifies a numeric type, this column contains the (declared or implicit) scale of the type for this column. The scale indicates the number of digits after the decimal point. For all other data types, this column is `NULL`. | `INTEGER` | `2` |
| `datetime_precision` | Always `NULL`. | `INTEGER` | `NULL` |
| `interval_type` | Always `NULL`. | `VARCHAR` | `NULL` |
| `interval_precision` | Always `NULL`. | `INTEGER` | `NULL` |
| `character_set_catalog` | Always `NULL`. | `VARCHAR` | `NULL` |
| `character_set_schema` | Always `NULL`. | `VARCHAR` | `NULL` |
| `character_set_name` | Always `NULL`. | `VARCHAR` | `NULL` |
| `collation_catalog` | Always `NULL`. | `VARCHAR` | `NULL` |
| `collation_schema` | Always `NULL`. | `VARCHAR` | `NULL` |
| `collation_name` | Always `NULL`. | `VARCHAR` | `NULL` |
| `domain_catalog` | Always `NULL`. | `VARCHAR` | `NULL` |
| `domain_schema` | Always `NULL`. | `VARCHAR` | `NULL` |
| `domain_name` | Always `NULL`. | `VARCHAR` | `NULL` |
| `udt_catalog` | Always `NULL`. | `VARCHAR` | `NULL` |
| `udt_schema` | Always `NULL`. | `VARCHAR` | `NULL` |
| `udt_name` | Always `NULL`. | `VARCHAR` | `NULL` |
| `scope_catalog` | Always `NULL`. | `VARCHAR` | `NULL` |
| `scope_schema` | Always `NULL`. | `VARCHAR` | `NULL` |
| `scope_name` | Always `NULL`. | `VARCHAR` | `NULL` |
| `maximum_cardinality` | Always `NULL`. | `BIGINT` | `NULL` |
| `dtd_identifier` | Always `NULL`. | `VARCHAR` | `NULL` |
| `is_self_referencing` | Always `NULL`. | `BOOLEAN` | `NULL` |
| `is_identity` | Always `NULL`. | `BOOLEAN` | `NULL` |
| `identity_generation` | Always `NULL`. | `VARCHAR` | `NULL` |
| `identity_start` | Always `NULL`. | `VARCHAR` | `NULL` |
| `identity_increment` | Always `NULL`. | `VARCHAR` | `NULL` |
| `identity_maximum` | Always `NULL`. | `VARCHAR` | `NULL` |
| `identity_minimum` | Always `NULL`. | `VARCHAR` | `NULL` |
| `identity_cycle` | Always `NULL`. | `BOOLEAN` | `NULL` |
| `is_generated` | `ALWAYS` if the column is a [generated column]({% link docs/2.0/sql/statements/create_table.md %}#generated-columns), `NEVER` otherwise. Before DuckDB 2.0.0, always `NULL`. | `VARCHAR` | `'NEVER'` |
| `generation_expression` | If the column is a generated column, the expression used to compute it; `NULL` otherwise. Before DuckDB 2.0.0, always `NULL`. | `VARCHAR` | `NULL` |
| `is_updatable` | Always `NULL`. | `BOOLEAN` | `NULL` |
| `COLUMN_COMMENT` | The comment on the column, set with [`COMMENT ON COLUMN`]({% link docs/2.0/sql/statements/comment_on.md %}); `NULL` if it has none. | `VARCHAR` | `'Price in euros'` |

### `constraint_column_usage`: Constraint Column Usage

This view describes all columns in the attached databases that are used by some constraint. For a check constraint, this view identifies the columns that are used in the check expression. `NOT NULL` constraints are not listed. For a foreign key constraint, this view identifies the columns that the foreign key references. For a unique or primary key constraint, this view identifies the constrained columns.

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `table_catalog` | Name of the database that contains the table that contains the column that is used by some constraint | `VARCHAR` | `'my_db'` |
| `table_schema` | Name of the schema that contains the table that contains the column that is used by some constraint | `VARCHAR` | `'main'` |
| `table_name` | Name of the table that contains the column that is used by some constraint | `VARCHAR` | `'widgets'` |
| `column_name` | Name of the column that is used by some constraint | `VARCHAR` | `'price'` |
| `constraint_catalog` | Name of the database that contains the constraint | `VARCHAR` | `'my_db'` |
| `constraint_schema` | Name of the schema that contains the constraint | `VARCHAR` | `'main'` |
| `constraint_name` | Name of the constraint | `VARCHAR` | `'exam_id_students_id_fkey'` |
| `constraint_type` | Type of the constraint: `CHECK`, `FOREIGN KEY`, `PRIMARY KEY` or `UNIQUE`. | `VARCHAR` | `'FOREIGN KEY'` |
| `constraint_text` | The constraint as SQL. | `VARCHAR` | `'FOREIGN KEY (exam_id) REFERENCES students(id)'` |

### `constraint_table_usage`: Constraint Table Usage

The `constraint_table_usage` table lists the [constraints]({% link docs/2.0/sql/constraints.md %}) of the tables in all attached databases, one row per constraint, from [`duckdb_constraints()`]({% link docs/2.0/sql/meta/duckdb_table_functions.md %}#duckdb_constraints). `NOT NULL` constraints are not listed.

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `table_catalog` | Name of the database that contains the table the constraint is defined on. | `VARCHAR` | `'my_db'` |
| `table_schema` | Name of the schema that contains the table the constraint is defined on. | `VARCHAR` | `'main'` |
| `table_name` | Name of the table the constraint is defined on. | `VARCHAR` | `'exams'` |
| `constraint_catalog` | Name of the database that contains the constraint. | `VARCHAR` | `'my_db'` |
| `constraint_schema` | Name of the schema that contains the constraint. | `VARCHAR` | `'main'` |
| `constraint_name` | Name of the constraint. | `VARCHAR` | `'exams_exam_id_id_fkey'` |
| `constraint_type` | Type of the constraint: `CHECK`, `FOREIGN KEY`, `PRIMARY KEY` or `UNIQUE`. | `VARCHAR` | `'FOREIGN KEY'` |

### `key_column_usage`: Key Column Usage

The `key_column_usage` table lists the columns of the [primary key, unique]({% link docs/2.0/sql/constraints.md %}#primary-key-and-unique-constraint) and [foreign key]({% link docs/2.0/sql/constraints.md %}#foreign-keys) constraints of the tables in all attached databases, one row per constraint and column, from [`duckdb_constraints()`]({% link docs/2.0/sql/meta/duckdb_table_functions.md %}#duckdb_constraints).

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `constraint_catalog` | Name of the database that contains the constraint. | `VARCHAR` | `'my_db'` |
| `constraint_schema` | Name of the schema that contains the constraint. | `VARCHAR` | `'main'` |
| `constraint_name` | Name of the constraint. | `VARCHAR` | `'exams_exam_id_fkey'` |
| `table_catalog` | Name of the database that contains the table that contains the column that is restricted by this constraint. | `VARCHAR` | `'my_db'` |
| `table_schema` | Name of the schema that contains the table that contains the column that is restricted by this constraint. | `VARCHAR` | `'main'` |
| `table_name` | Name of the table that contains the column that is restricted by this constraint. | `VARCHAR` | `'exams'` |
| `column_name` | Name of the column that is restricted by this constraint. | `VARCHAR` | `'exam_id'` |
| `ordinal_position` | Ordinal position of the column within the constraint key (count starts at 1). | `BIGINT` | `1` |
| `position_in_unique_constraint` | For a foreign-key constraint, ordinal position of the referenced column within its unique constraint (count starts at `1`); otherwise `NULL`. | `BIGINT` | `1` |

### `referential_constraints`: Referential Constraints

The `referential_constraints` table lists the [foreign key constraints]({% link docs/2.0/sql/constraints.md %}#foreign-keys) of the tables in all attached databases, one row per foreign key, with the primary key or unique constraint it references.

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `constraint_catalog` | Name of the database containing the constraint. | `VARCHAR` | `'my_db'` |
| `constraint_schema` | Name of the schema containing the constraint. | `VARCHAR` | `main` |
| `constraint_name` | Name of the constraint. | `VARCHAR` | `exam_id_students_id_fkey` |
| `unique_constraint_catalog` | Name of the database that contains the unique or primary key constraint that the foreign key constraint references. | `VARCHAR` | `'my_db'` |
| `unique_constraint_schema` | Name of the schema that contains the unique or primary key constraint that the foreign key constraint references. | `VARCHAR` | `'main'` |
| `unique_constraint_name` | Name of the unique or primary key constraint that the foreign key constraint references. | `VARCHAR` | `'students_id_pkey'` |
| `match_option` | Match option of the foreign key constraint. Always `NONE`. | `VARCHAR` | `'NONE'` |
| `update_rule` | Update rule of the foreign key constraint. Always `NO ACTION`. | `VARCHAR` | `'NO ACTION'` |
| `delete_rule` | Delete rule of the foreign key constraint. Always `NO ACTION`. | `VARCHAR` | `'NO ACTION'` |

### `schemata`: Database, Catalog, and Schema

The top level catalog view is `information_schema.schemata`. It lists the catalogs and the schemas present in the database and has the following layout:

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `catalog_name` | Name of the database that the schema is contained in. | `VARCHAR` | `'my_db'` |
| `schema_name` | Name of the schema. | `VARCHAR` | `'main'` |
| `schema_owner` | Always `'duckdb'`. | `VARCHAR` | `'duckdb'` |
| `default_character_set_catalog` | Applies to a feature not available in DuckDB. | `VARCHAR` | `NULL` |
| `default_character_set_schema` | Applies to a feature not available in DuckDB. | `VARCHAR` | `NULL` |
| `default_character_set_name` | Applies to a feature not available in DuckDB. | `VARCHAR` | `NULL` |
| `sql_path` | Always `NULL`. | `VARCHAR` | `NULL` |

### `table_constraints`: Table Constraints

The `table_constraints` table lists the [constraints]({% link docs/2.0/sql/constraints.md %}) of the tables in all attached databases, one row per constraint, from [`duckdb_constraints()`]({% link docs/2.0/sql/meta/duckdb_table_functions.md %}#duckdb_constraints). A `NOT NULL` constraint is listed with the `constraint_type` `CHECK`.

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `constraint_catalog` | Name of the database that contains the constraint. | `VARCHAR` | `'my_db'` |
| `constraint_schema` | Name of the schema that contains the constraint. | `VARCHAR` | `'main'` |
| `constraint_name` | Name of the constraint. | `VARCHAR` | `'exams_exam_id_fkey'` |
| `table_catalog` | Name of the database that contains the table. | `VARCHAR` | `'my_db'` |
| `table_schema` | Name of the schema that contains the table. | `VARCHAR` | `'main'` |
| `table_name` | Name of the table. | `VARCHAR` | `'exams'` |
| `constraint_type` | Type of the constraint: `CHECK`, `FOREIGN KEY`, `PRIMARY KEY`, or `UNIQUE`. | `VARCHAR` | `'FOREIGN KEY'` |
| `is_deferrable` | `YES` if the constraint is deferrable, `NO` if not. | `VARCHAR` | `'NO'` |
| `initially_deferred` | `YES` if the constraint is deferrable and initially deferred, `NO` if not. | `VARCHAR` | `'NO'` |
| `enforced` | Always `YES`. | `VARCHAR` | `'YES'` |
| `nulls_distinct` | If the constraint is a unique constraint, then `YES` if the constraint treats `NULL`s as distinct or `NO` if it treats `NULL`s as not distinct, otherwise `NULL` for other types of constraints. | `VARCHAR` | `'YES'` |

### `tables`: Tables and Views

The view that describes the catalog information for tables and views is `information_schema.tables`. It lists the tables and views of the attached databases and has the following layout:

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `table_catalog` | The catalog the table or view belongs to. | `VARCHAR` | `'my_db'` |
| `table_schema` | The schema the table or view belongs to. | `VARCHAR` | `'main'` |
| `table_name` | The name of the table or view. | `VARCHAR` | `'widgets'` |
| `table_type` | The type of table. One of: `BASE TABLE`, `LOCAL TEMPORARY`, `VIEW`. | `VARCHAR` | `'BASE TABLE'` |
| `self_referencing_column_name` | Applies to a feature not available in DuckDB. | `VARCHAR` | `NULL` |
| `reference_generation` | Applies to a feature not available in DuckDB. | `VARCHAR` | `NULL` |
| `user_defined_type_catalog` | If the table is a typed table, the name of the database that contains the underlying data type, else `NULL`. Currently unimplemented. | `VARCHAR` | `NULL` |
| `user_defined_type_schema` | If the table is a typed table, the name of the schema that contains the underlying data type, else `NULL`. Currently unimplemented. | `VARCHAR` | `NULL` |
| `user_defined_type_name` | If the table is a typed table, the name of the underlying data type, else `NULL`. Currently unimplemented. | `VARCHAR` | `NULL` |
| `is_insertable_into` | `YES` if the table is insertable into, `NO` if not (Base tables are always insertable into, views not necessarily.) | `VARCHAR` | `'YES'` |
| `is_typed` | `YES` if the table is a typed table, `NO` if not. | `VARCHAR` | `'NO'` |
| `commit_action` | `PRESERVE` for a temporary table, `NULL` otherwise. | `VARCHAR` | `NULL` |
| `TABLE_COMMENT` | The comment on the table or view, set with [`COMMENT ON`]({% link docs/2.0/sql/statements/comment_on.md %}); `NULL` if it has none. | `VARCHAR` | `'Widgets for sale'` |

### `views`: Views

The `views` table lists the [views]({% link docs/2.0/sql/statements/create_view.md %}) of all attached databases, one row per view, from [`duckdb_views()`]({% link docs/2.0/sql/meta/duckdb_table_functions.md %}#duckdb_views). Unlike `tables`, it also lists DuckDB's internal views, such as the `information_schema` tables themselves, in the database `system`.

| Column | Description | Type | Example |
|:--|:---|:-|:-|
| `table_catalog` | Name of the database that contains the view. | `VARCHAR` | `'my_db'` |
| `table_schema` | Name of the schema that contains the view. | `VARCHAR` | `'main'` |
| `table_name` | Name of the view. | `VARCHAR` | `'cheap_widgets'` |
| `view_definition` | The `CREATE VIEW` statement of the view. | `VARCHAR` | `'CREATE VIEW cheap_widgets AS SELECT * FROM widgets WHERE (price < 5);'` |
| `check_option` | Always `'NONE'`. | `VARCHAR` | `'NONE'` |
| `is_updatable` | Always `'NO'`. | `VARCHAR` | `'NO'` |
| `is_insertable_into` | Always `'NO'`. | `VARCHAR` | `'NO'` |
| `is_trigger_updatable` | Always `'NO'`. | `VARCHAR` | `'NO'` |
| `is_trigger_deletable` | Always `'NO'`. | `VARCHAR` | `'NO'` |
| `is_trigger_insertable_into` | Always `'NO'`. | `VARCHAR` | `'NO'` |

## Catalog Functions

Several functions are also provided to see details about the catalogs and schemas that are configured in the database.

| Function | Description | Example | Result |
|:--|:---|:--|:--|
| `current_catalog()` | Return the name of the currently active catalog. Default is memory. | `current_catalog()` | `'memory'` |
| `current_schema()` | Return the name of the currently active schema. Default is main. | `current_schema()` | `'main'` |
| `current_schemas(boolean)` | Return list of schemas. Pass a parameter of `true` to include implicit schemas. | `current_schemas(true)` | `['main', 'main', 'main', 'pg_catalog']` |
