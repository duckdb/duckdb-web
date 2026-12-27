---
layout: docu
redirect_from:
- /docs/current/core_extensions/aws/interact_with_aws_sdk
- /docs/preview/core_extensions/aws/interact_with_aws_sdk
- /docs/stable/core_extensions/aws/interact_with_aws_sdk
title: Interacting with AWS SDK from SQL
---

> New The `aws_sdk_*` functions are a recent addition to the `aws` extension. If they are missing, update the extension with [`UPDATE EXTENSIONS`]({% link docs/2.0/sql/statements/update_extensions.md %}).

The `aws` extension exposes the AWS SDK's service models to SQL through a family of `aws_sdk_*` functions: `aws_sdk_call` calls any operation of any AWS service, `aws_sdk_models` and its companions list which services and operations are available and where their models come from, and a set of inspection functions shows what a call would do without sending it. All of them authenticate with the [AWS secrets]({% link docs/2.0/core_extensions/aws/secret_type.md %}) of this section.

| Function | Purpose |
|---|---|
| [`aws_sdk_call`](#calling-an-operation-aws_sdk_call) | Call one operation of one service, as a table function or a scalar function |
| [`aws_sdk_models`, `aws_sdk_models_sources`, `aws_sdk_models_version`](#listing-services-and-models) | List the available services and the model sources behind them |
| [`aws_sdk_implemented_traits`, `aws_sdk_resolve_endpoint`, `aws_sdk_customizations`, `aws_sdk_parse_response`](#inspecting-the-interpreter) | Inspect the interpreter offline, without an AWS call |

## Calling an Operation: `aws_sdk_call`

`aws_sdk_call` calls any operation of any AWS service directly from SQL. There is no per-service client code: the extension embeds the service models that the AWS CLI and [botocore](https://github.com/boto/botocore) are generated from, and a model-driven interpreter builds, signs, sends, and parses each request from them. Operations are named in CLI vocabulary:

```sql
-- as a table function: one row per item of the primary result key, model-typed columns
FROM aws_sdk_call('sts get-caller-identity', options := {region: 'eu-central-1'});
FROM aws_sdk_call('s3 list-buckets');
FROM aws_sdk_call('ec2 describe-instances', inputs := {Filters: [{Name: 'instance-type', Values: ['t3.micro']}]});
```

```sql
-- as a scalar function: one call per row, the whole response as a VARIANT
SELECT name, aws_sdk_call('s3 get-bucket-location', inputs := {Bucket: name}).LocationConstraint
FROM aws_sdk_call('s3 list-buckets');
```

## Signature

Both entry points share one signature. `op` is positional; everything else is a keyword argument and may be omitted:

```sql
aws_sdk_call('⟨service⟩ ⟨operation⟩', inputs := {...}, output_format := '...', options := {...})
```

* `op`: the service and operation, in CLI vocabulary (`'s3 list-objects-v2'`). The model's PascalCase operation name (`'s3 ListObjectsV2'`) is accepted as well.
* `inputs`: the operation's input as a `STRUCT`, with the member names of the service model — or a JSON string of the form `aws ⟨service⟩ ⟨operation⟩ --cli-input-json`{:.language-bash .highlight} would take.
* `output_format` (table function only): `'columns'` (the default) returns model-typed columns; `'variant'` returns each page or item as one `VARIANT` value.
* `options`: how the call is made, see below.

The scalar form takes the same `op`, `inputs`, and `options`, always returns one `VARIANT` per row, makes exactly one call per row (no automatic pagination), and runs a chunk's calls serially in row order, stopping at the first failing row — so with mutating operations, no call starts after one has failed.

## Options

| Option | Description |
|---|-------|
| `region`, `endpoint`, `secret` | Where to send the call and which secret signs it. The region falls back to the secret's region, `s3_region`, `AWS_REGION` / `AWS_DEFAULT_REGION`, and the profile, in that order; the secret falls back as described under [which secret an AWS API call uses]({% link docs/2.0/core_extensions/aws/secret_type.md %}#which-secret-an-aws-api-call-uses). |
| `unsigned` | Send the request anonymously (like `aws --no-sign-request`{:.language-bash .highlight}): credentials are never resolved and no `Authorization` header is sent. Refused together with `secret`. |
| `retry` | A retry count, or a struct `{mode, max_attempts, base, cap}`. |
| `timeout` | The per-request timeout. |
| `max_body_size` | Bound on the accepted response body; an oversized body becomes a `ResponseTooLarge` error row. |
| `paginate` | Default `true` for operations with a paginator; `false` sends a single request. |
| `max_items`, `page_size` | The paging controls of the CLI: `max_items` bounds the emitted items, `page_size` sets the paginator's limit key on every page request. |
| `empty_status` | An empty listing returns zero rows; `empty_status := true` emits one ok row with `NULL` outputs instead, so `call_status` stays observable. |
| `fips`, `dualstack`, `force_path_style`, `accelerate` | Endpoint flavors. |
| `on_error` | `'status'` (default) reports service errors as rows; `'raise'` turns them into exceptions. |
| `dry_run` | Build and sign the request without sending it, see [Dry Run](#dry-run). |
| `disable_request_compression`, `request_min_compression_size_bytes` | The request-compression controls of the AWS SDKs. |
| `models_source` | A per-call override of the [`aws_sdk_models_source` setting]({% link docs/2.0/core_extensions/aws/settings.md %}#aws_sdk_models_source). |

## The `call_status` Column

Every result starts with a `call_status` column:

```sql
STRUCT(ok BOOLEAN, http_status INTEGER, code VARCHAR, message VARCHAR, request_id VARCHAR,
       attempts INTEGER, elapsed INTERVAL, continuation_token VARCHAR, page_offset BIGINT)
```

There are two error channels:

* A *service* error — the call reached AWS and AWS said no — becomes a row whose `call_status` tells the story, so a listing over many accounts or regions does not abort on the first denied call. `on_error := 'raise'` turns it into an exception instead.
* A *bind-time refusal* — an unknown service, operation, or input member, a missing required member, an unimplemented model trait — is always an exception, raised before anything is sent.

## Pagination

Operations with a modeled paginator stream lazily, one page per pull, unnested to one row per item of the primary result key — a `LIMIT` stops fetching after the page that satisfies it, and each row carries its own page's `call_status`. A failure on a later page appends one trailing error row whose `call_status.continuation_token` (and `page_offset`, for mid-page truncation by `max_items`) says where to resume; passing the token as the operation's own continuation input member resumes the listing. An operation without a modeled paginator still paginates when its model follows the usual token convention (`NextToken`-style members in input and output); `paginate := false` opts out.

## Dry Run

A `dry_run` call builds and signs the request without sending it. The result gains a `call_request` column — `STRUCT(method, url, headers, body)` — and keeps the real call's output columns (`NULL` on the one row), so SQL written against the real schema binds and runs. Since the host of the signed URL carries the resolved region, a dry run also shows exactly which region and identity a call would use:

```sql
SELECT aws_sdk_call('sts get-caller-identity', options := {dry_run: true, region: 'eu-central-1'}).call_request.url;
```

```text
https://sts.eu-central-1.amazonaws.com
```

## Listing Services and Models

The lister functions show which services are callable and where their models come from, without making any AWS call:

| Function | Description |
|---|-------|
| `aws_sdk_models()` | Lists the services the configured model source offers, one row per service with its API version, source, and location. `aws_sdk_models(all_sources := true)` also shows models cached under other sources. |
| `aws_sdk_models_sources()` | The places the configured [`aws_sdk_models_source`]({% link docs/2.0/core_extensions/aws/settings.md %}#aws_sdk_models_source) reads models from, one row per place in precedence order. |
| `aws_sdk_models_version()` | The provenance of the baked models as one `STRUCT`: the botocore version, commit, and date the generator read, and how many services this build carries. |

```sql
FROM aws_sdk_models();
SELECT (aws_sdk_models_version()).botocore_version;
```

## Inspecting the Interpreter

A set of companion functions exposes what the interpreter would do with a call, again without sending anything:

| Function | Description |
|---|-------|
| `aws_sdk_implemented_traits()` | The model traits the interpreter implements. An operation whose model carries a trait outside this set is refused at bind time instead of sending a best-effort, non-conformant request. |
| `aws_sdk_resolve_endpoint(service, params_json)` | Runs the service's endpoint-rules engine offline on raw ruleset parameters (`Region`, `UseFIPS`, …) and returns the resolved endpoint as a JSON document. |
| `aws_sdk_customizations()` | The botocore-parity customizations applied on top of the models — client behavior botocore keeps outside the service models. |
| `aws_sdk_parse_response(op, status, headers_json, body, body_is_base64)` | Parses a raw AWS HTTP response offline, exactly as `aws_sdk_call` would, and returns the output or error tree as a JSON document. |

For example:

```sql
SELECT aws_sdk_resolve_endpoint('s3tables', '{"Region": "eu-central-1"}');
FROM aws_sdk_implemented_traits();
```

## Service Models

The models come from [botocore](https://github.com/boto/botocore), stored compressed per service inside the extension and decompressed lazily on first use. The [`aws_sdk_models_source` setting]({% link docs/2.0/core_extensions/aws/settings.md %}#aws_sdk_models_source) switches to a local botocore-layout folder or to the models of an installed AWS CLI, which makes newer services and operations callable without updating the extension:

```sql
SET aws_sdk_models_source = 'cli';
```

Whatever is configured is the only model source: a service absent from it is unknown, even when a baked model of it exists.

## Limitations

* The interpreter never sends a best-effort request: an operation whose model needs an unimplemented trait — request event streams, for example — is refused up front, with the gap named. `aws_sdk_implemented_traits()` lists the implemented set.
* There is no surface for generating presigned URLs.
* DuckDB-Wasm builds embed a reduced model set (`cloudformation`, `rds`, `redshift`, `redshift-serverless`, `s3`, `s3tables`) to keep the browser download small; reaching other services needs a folder model source.
