---
layout: docu
redirect_from:
- /docs/sql/functions/numeric
- /docs/stable/sql/functions/numeric
- /docs/test/functions/math
- /docs/current/sql/functions/numeric
- /docs/lts/sql/functions/numeric
- /docs/preview/sql/functions/numeric
title: Numeric Functions
---

<!-- markdownlint-disable MD001 -->

## Numeric Operators

The table below shows the available mathematical operators for [numeric types]({% link docs/2.0/sql/data_types/numeric.md %}).

<!-- markdownlint-disable MD056 -->

| Operator | Description | Example | Result |
|-|-----|--|-|
| `+`      | Addition                  | `2 + 3`   | `5`   |
| `-`      | Subtraction               | `2 - 3`   | `-1`  |
| `*`      | Multiplication            | `2 * 3`   | `6`   |
| `/`      | Float division            | `5 / 2`   | `2.5` |
| `//`     | Division                  | `5 // 2`  | `2`   |
| `%`      | Modulo (remainder)        | `5 % 4`   | `1`   |
| `**`     | Exponent                  | `3 ** 4`  | `81.0` |
| `^`      | Exponent (alias for `**`) | `3 ^ 4`   | `81.0` |
| `&`      | Bitwise AND               | `91 & 15` | `11`  |
| `|`      | Bitwise OR                | `32 | 3`  | `35`  |
| `<<`     | Bitwise shift left        | `1 << 4`  | `16`  |
| `>>`     | Bitwise shift right       | `8 >> 2`  | `2`   |
| `~`      | Bitwise negation          | `~15`     | `-16` |
| `!`      | Factorial of `x`          | `4!`      | `24`  |

<!-- markdownlint-enable MD056 -->

`**` and `^` always return a `DOUBLE` value.

### Division and Modulo Operators

There are two division operators: `/` and `//`.
`/` implements floating-point division and is intended for operands with floating-point types (`FLOAT` and `DOUBLE`).
`DECIMAL`- or integer type operands to `/` are implicitly cast to a floating-point type, so `5 / 2` returns `2.5`.
`//` performs integer division if both operands have an integer type: `5 // 2` returns `2`.
For all other operand types, `//` behaves the same as `/` for a non-zero divisor.

Integer division with `//` rounds the result toward zero: `-7 // 2` returns `-3`.

The modulo operator `%` returns the remainder after dividing the dividend by the divisor.
A non-zero result of `%` has the sign of the dividend: `-7.5 % 2` returns `-1.5`.

#### Division by Zero

The following operators raise an `Invalid Input Error` when the divisor operand has a zero value:

* `//`.
* `%`, if both operands have a `DECIMAL`- or integer type.
* `/`, if the dividend has an `INTERVAL` type.

A [`TRY` expression]({% link docs/2.0/sql/expressions/try.md %}) prevents division by zero from raising an `Invalid Input Error`.
`TRY(5 // 0)` returns `NULL`.

The following operators return a special floating-point value when the divisor operand has a zero value:

* `/` returns `inf` (infinity) or `-inf` if the dividend is non-zero, and `nan` (not a number) if the dividend is zero.
* `%` returns `nan` if at least one operand has a floating-point type.

These [special floating-point values]({% link docs/2.0/sql/data_types/numeric.md %}#floating-point-types) follow the IEEE 754 standard.

#### Configuration Options

The following configuration options change the default behavior described above:

| Configuration option | Default | Description |
|:--|:--|:--|
| [`ieee_floating_point_ops`]({% link docs/2.0/configuration/overview.md %}#global-configuration-options) | `true` | When `false`, division by zero does not result in special floating-point values like `inf`, `-inf` and `nan`. An `Invalid Input Error` is raised instead. |
| [`integer_division`]({% link docs/2.0/configuration/overview.md %}#global-configuration-options) | `false` | When `true`, every `/` is rewritten to `//`. As a consequence, `/` performs integer division if both operands have an integer type: `5 / 2` returns `2`. Division by zero with `/` raises an `Invalid Input Error` regardless of the operand data types. |

### Supported Types

The bitwise, bitwise negation, and factorial operators work only on integral data types,
whereas the others are available for all numeric data types.

## Numeric Functions

The table below shows the available mathematical functions.

| Name | Description |
|:--|:-------|
| [`@(x)`](#x) | Absolute value. Parentheses are optional if `x` is a column name. |
| [`abs(x)`](#absx) | Absolute value. |
| [`acos(x)`](#acosx) | Computes the inverse cosine of `x`. |
| [`acosh(x)`](#acoshx) | Computes the inverse hyperbolic cosine of `x`. |
| [`add(x, y)`](#addx-y) | Alias for `x + y`. |
| [`asin(x)`](#asinx) | Computes the inverse sine of `x`. |
| [`asinh(x)`](#asinhx) | Computes the inverse hyperbolic sine of `x`. |
| [`atan(x)`](#atanx) | Computes the inverse tangent of `x`. |
| [`atanh(x)`](#atanhx) | Computes the inverse hyperbolic tangent of `x`. |
| [`atan2(y, x)`](#atan2y-x) | Computes the inverse tangent of `(y, x)`. |
| [`binom(n, k)`](#binomn-k) | Computes the binomial coefficient of `n` and `k`, i.e., the number of ways to choose `k` elements from a set of `n` elements. Returns a `HUGEINT`. |
| [`bit_count(x)`](#bit_countx) | Returns the number of bits that are set. |
| [`cbrt(x)`](#cbrtx) | Returns the cube root of the number. |
| [`ceil(x)`](#ceilx) | Rounds the number up. |
| [`ceiling(x)`](#ceilingx) | Rounds the number up. Alias of `ceil`. |
| [`cos(x)`](#cosx) | Computes the cosine of `x`. |
| [`cosh(x)`](#coshx) | Computes the hyperbolic cosine of `x`. |
| [`cot(x)`](#cotx) | Computes the cotangent of `x`. |
| [`decimal_division(x, y)`](#decimal_divisionx-y) | Divides `x` by `y` using exact decimal arithmetic, returning a `DECIMAL`. |
| [`degrees(x)`](#degreesx) | Converts radians to degrees. |
| [`divide(x, y)`](#dividex-y) | Alias for `x // y`. |
| [`even(x)`](#evenx) | Round to next even number by rounding away from zero. |
| [`exp(x)`](#expx) | Computes `e ** x`. |
| [`factorial(x)`](#factorialx) | See the `!` operator. Computes the product of the current integer and all integers below it. |
| [`fdiv(x, y)`](#fdivx-y) | Divides `x` by `y` and rounds the result down, unlike `//`. Returns a `FLOAT` value if one argument is a `FLOAT` and no argument is a `DOUBLE`. Otherwise returns a `DOUBLE` value. |
| [`floor(x)`](#floorx) | Rounds the number down. |
| [`fmod(x, y)`](#fmodx-y) | Returns the remainder after dividing `x` by `y`. A non-zero result has the sign of `y`. Returns a `FLOAT` value if one argument is a `FLOAT` and no argument is a `DOUBLE`. Otherwise returns a `DOUBLE` value. |
| [`gamma(x)`](#gammax) | Interpolation of the factorial of `x - 1`. Fractional inputs are allowed. |
| [`gcd(x, y)`](#gcdx-y) | Computes the greatest common divisor of `x` and `y`. |
| [`greatest_common_divisor(x, y)`](#greatest_common_divisorx-y) | Computes the greatest common divisor of `x` and `y`. |
| [`greatest(x1, x2, ...)`](#greatestx1-x2-) | Selects the largest value. |
| [`isfinite(x)`](#isfinitex) | Returns true if the floating point value is finite, false otherwise. |
| [`isinf(x)`](#isinfx) | Returns true if the floating point value is infinite, false otherwise. |
| [`isnan(x)`](#isnanx) | Returns true if the floating point value is not a number, false otherwise. |
| [`lcm(x, y)`](#lcmx-y) | Computes the least common multiple of `x` and `y`. |
| [`least_common_multiple(x, y)`](#least_common_multiplex-y) | Computes the least common multiple of `x` and `y`. |
| [`least(x1, x2, ...)`](#leastx1-x2-) | Selects the smallest value. |
| [`lgamma(x)`](#lgammax) | Computes the log of the `gamma` function. |
| [`ln(x)`](#lnx) | Computes the natural logarithm of `x`. |
| [`log(x)`](#logx) | Computes the base-10 logarithm of `x`. |
| [`log10(x)`](#log10x) | Alias of `log`. Computes the base-10 logarithm of `x`. |
| [`log2(x)`](#log2x) | Computes the base-2 log of `x`. |
| [`mod(x, y)`](#modx-y) | Alias for `x % y`. |
| [`multiply(x, y)`](#multiplyx-y) | Alias for `x * y`. |
| [`nextafter(x, y)`](#nextafterx-y) | Return the next floating point value after `x` in the direction of `y`. |
| [`pi()`](#pi) | Returns the value of pi. |
| [`pow(x, y)`](#powx-y) | Alias for `x ** y`. Always returns a `DOUBLE` value. |
| [`power(x, y)`](#powerx-y) | Alias for `x ** y`. Always returns a `DOUBLE` value. |
| [`radians(x)`](#radiansx) | Converts degrees to radians. |
| [`random()`](#random) | Returns a random number `x` in the range `0.0 <= x < 1.0`. |
| [`round_even(v NUMERIC, s INTEGER)`](#round_evenv-numeric-s-integer) | Alias of `roundbankers(v, s)`. Round to `s` decimal places using the [_rounding half to even_ rule](https://en.wikipedia.org/wiki/Rounding#Rounding_half_to_even). Values `s < 0` are allowed. |
| [`roundbankers(v NUMERIC, s INTEGER)`](#round_evenv-numeric-s-integer) | Alias of `round_even(v, s)`. Round to `s` decimal places using the [_rounding half to even_ rule](https://en.wikipedia.org/wiki/Rounding#Rounding_half_to_even). Values `s < 0` are allowed. |
| [`round(v NUMERIC, s INTEGER)`](#roundv-numeric-s-integer) | Round to `s` decimal places, rounding exact halfway cases away from zero. Values `s < 0` are allowed. Use `round_even` or `roundbankers` for half-to-even rounding. |
| [`setseed(x)`](#setseedx) | Sets the seed to be used for the random function. |
| [`sign(x)`](#signx) | Returns the sign of `x` as -1, 0, or 1. |
| [`signbit(x)`](#signbitx) | Returns whether the signbit is set or not. |
| [`sin(x)`](#sinx) | Computes the sin of `x`. |
| [`sinh(x)`](#sinhx) | Computes the hyperbolic sine of `x`. |
| [`sqrt(x)`](#sqrtx) | Returns the square root of the number. |
| [`subtract(x, y)`](#subtractx-y) | Alias for `x - y`. |
| [`tan(x)`](#tanx) | Computes the tangent of `x`. |
| [`tanh(x)`](#tanhx) | Computes the hyperbolic tangent of `x`. |
| [`trunc(x)`](#truncx) | Truncates the number. |
| [`xor(x, y)`](#xorx-y) | Bitwise XOR. |

#### `@(x)`

<div class="nostroke_table"></div>

| **Description** | Absolute value. Parentheses are optional if `x` is a column name. |
| **Example** | `@(-17.4)` |
| **Result** | `17.4` |
| **Alias** | `abs` |

#### `abs(x)`

<div class="nostroke_table"></div>

| **Description** | Absolute value. |
| **Example** | `abs(-17.4)` |
| **Result** | `17.4` |
| **Alias** | `@` |

#### `acos(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the inverse cosine of `x`. |
| **Example** | `acos(0.5)` |
| **Result** | `1.0471975511965976` |

#### `acosh(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the inverse hyperbolic cosine of `x`. |
| **Example** | `acosh(1.5)` |
| **Result** | `0.9624236501192069` |

#### `add(x, y)`

<div class="nostroke_table"></div>

| **Description** | Alias for `x + y`. |
| **Example** | `add(2, 3)` |
| **Result** | `5` |

#### `asin(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the inverse sine of `x`. |
| **Example** | `asin(0.5)` |
| **Result** | `0.5235987755982989` |

#### `asinh(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the inverse hyperbolic sine of `x`. |
| **Example** | `asinh(0.5)` |
| **Result** | `0.48121182505960347` |

#### `atan(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the inverse tangent of `x`. |
| **Example** | `atan(0.5)` |
| **Result** | `0.4636476090008061` |

#### `atanh(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the inverse hyperbolic tangent of `x`. |
| **Example** | `atanh(0.5)` |
| **Result** | `0.5493061443340549` |

#### `atan2(y, x)`

<div class="nostroke_table"></div>

| **Description** | Computes the inverse tangent (y, x). |
| **Example** | `atan2(0.5, 0.5)` |
| **Result** | `0.7853981633974483` |

#### `binom(n, k)`

<div class="nostroke_table"></div>

| **Description** | Computes the binomial coefficient of `n` and `k`, i.e., the number of ways to choose `k` elements from a set of `n` elements. Returns a `HUGEINT`. |
| **Example** | `binom(5, 2)` |
| **Result** | `10` |

#### `bit_count(x)`

<div class="nostroke_table"></div>

| **Description** | Returns the number of bits that are set. |
| **Example** | `bit_count(31)` |
| **Result** | `5` |

#### `cbrt(x)`

<div class="nostroke_table"></div>

| **Description** | Returns the cube root of the number. |
| **Example** | `cbrt(8)` |
| **Result** | `2.0` |

#### `ceil(x)`

<div class="nostroke_table"></div>

| **Description** | Rounds the number up. |
| **Example** | `ceil(17.4)` |
| **Result** | `18` |

#### `ceiling(x)`

<div class="nostroke_table"></div>

| **Description** | Rounds the number up. Alias of `ceil`. |
| **Example** | `ceiling(17.4)` |
| **Result** | `18` |

#### `cos(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the cosine of `x`. |
| **Example** | `cos(pi() / 3)` |
| **Result** | `0.5000000000000001 ` |

#### `cosh(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the hyperbolic cosine of `x`. |
| **Example** | `cosh(1)` |
| **Result** | `1.5430806348152437` |

#### `cot(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the cotangent of `x`. |
| **Example** | `cot(0.5)` |
| **Result** | `1.830487721712452` |

#### `decimal_division(x, y)`

<div class="nostroke_table"></div>

| **Description** | Divides the `DECIMAL` value `x` by `y` using exact decimal arithmetic with round-half-to-even, returning a `DECIMAL` rather than a `DOUBLE`. An optional third argument sets the scale of the result. |
| **Example** | `decimal_division(10.00, 4.00)` |
| **Result** | `2.500000` |

> New The `decimal_division` function was added in DuckDB 2.0.

#### `degrees(x)`

<div class="nostroke_table"></div>

| **Description** | Converts radians to degrees. |
| **Example** | `degrees(pi())` |
| **Result** | `180` |

#### `divide(x, y)`

<div class="nostroke_table"></div>

| **Description** | Alias for `x // y`. |
| **Example** | `divide(5, 2)` |
| **Result** | `2` |

#### `even(x)`

<div class="nostroke_table"></div>

| **Description** | Round to next even number by rounding away from zero. |
| **Example** | `even(2.9)` |
| **Result** | `4` |

#### `exp(x)`

<div class="nostroke_table"></div>

| **Description** | Computes `e ** x`. |
| **Example** | `exp(0.693)` |
| **Result** | `2` |

#### `factorial(x)`

<div class="nostroke_table"></div>

| **Description** | See the `!` operator. Computes the product of the current integer and all integers below it. |
| **Example** | `factorial(4)` |
| **Result** | `24` |

> Note In DuckDB 2.0, the `!` operator binds more tightly than in earlier versions. For example, `SELECT 2 * 3!;` now returns `12` (`2 * (3!)`), while in v1.5 it returned `720` (`(2 * 3)!`). Use parentheses to get the old behavior, e.g., `SELECT (2 * 3)!;`.

#### `fdiv(x, y)`

<div class="nostroke_table"></div>

| **Description** | Divides `x` by `y` and rounds the result down. Unlike `//`, `fdiv` rounds the result for all operand types: `fdiv(7.5, 2)` returns `3.0`. Unlike `//`, `fdiv` rounds a negative result down rather than toward zero: `fdiv(-7, 2)` returns `-4.0`. If `y` is zero, `fdiv` returns `inf`, `-inf` or `nan`. Returns a `FLOAT` value if one argument is a `FLOAT` and no argument is a `DOUBLE`. Otherwise returns a `DOUBLE` value. |
| **Example** | `fdiv(5, 2)` |
| **Result** | `2.0` |

#### `floor(x)`

<div class="nostroke_table"></div>

| **Description** | Rounds the number down. |
| **Example** | `floor(17.4)` |
| **Result** | `17` |

#### `fmod(x, y)`

<div class="nostroke_table"></div>

| **Description** | Returns the remainder after dividing `x` by `y`. Unlike `%`, a non-zero result has the sign of `y`: `fmod(-7.5, 2)` returns `0.5`. If `y` is zero, `fmod` returns `nan`. Returns a `FLOAT` value if one argument is a `FLOAT` and no argument is a `DOUBLE`. Otherwise returns a `DOUBLE` value. |
| **Example** | `fmod(5, 2)` |
| **Result** | `1.0` |

#### `gamma(x)`

<div class="nostroke_table"></div>

| **Description** | Interpolation of the factorial of `x - 1`. Fractional inputs are allowed. |
| **Example** | `gamma(5.5)` |
| **Result** | `52.34277778455352` |

#### `gcd(x, y)`

<div class="nostroke_table"></div>

| **Description** | Computes the greatest common divisor of `x` and `y`. |
| **Example** | `gcd(42, 57)` |
| **Result** | `3` |

#### `greatest_common_divisor(x, y)`

<div class="nostroke_table"></div>

| **Description** | Computes the greatest common divisor of `x` and `y`. |
| **Example** | `greatest_common_divisor(42, 57)` |
| **Result** | `3` |

#### `greatest(x1, x2, ...)`

<div class="nostroke_table"></div>

| **Description** | Selects the largest value. |
| **Example** | `greatest(3, 2, 4, 4)` |
| **Result** | `4` |

#### `isfinite(x)`

<div class="nostroke_table"></div>

| **Description** | Returns true if the floating point value is finite, false otherwise. |
| **Example** | `isfinite(5.5)` |
| **Result** | `true` |

#### `isinf(x)`

<div class="nostroke_table"></div>

| **Description** | Returns true if the floating point value is infinite, false otherwise. |
| **Example** | `isinf('Infinity'::float)` |
| **Result** | `true` |

#### `isnan(x)`

<div class="nostroke_table"></div>

| **Description** | Returns true if the floating point value is not a number, false otherwise. |
| **Example** | `isnan('NaN'::float)` |
| **Result** | `true` |

#### `lcm(x, y)`

<div class="nostroke_table"></div>

| **Description** | Computes the least common multiple of `x` and `y`. |
| **Example** | `lcm(42, 57)` |
| **Result** | `798` |

#### `least_common_multiple(x, y)`

<div class="nostroke_table"></div>

| **Description** | Computes the least common multiple of `x` and `y`. |
| **Example** | `least_common_multiple(42, 57)` |
| **Result** | `798` |

#### `least(x1, x2, ...)`

<div class="nostroke_table"></div>

| **Description** | Selects the smallest value. |
| **Example** | `least(3, 2, 4, 4)` |
| **Result** | `2` |

#### `lgamma(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the log of the `gamma` function. |
| **Example** | `lgamma(2)` |
| **Result** | `0` |

#### `ln(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the natural logarithm of `x`. |
| **Example** | `ln(2)` |
| **Result** | `0.693` |

#### `log(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the base-10 log of `x`. |
| **Example** | `log(100)` |
| **Result** | `2` |

#### `log10(x)`

<div class="nostroke_table"></div>

| **Description** | Alias of `log`. Computes the base-10 log of `x`. |
| **Example** | `log10(1000)` |
| **Result** | `3` |

#### `log2(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the base-2 log of `x`. |
| **Example** | `log2(8)` |
| **Result** | `3` |

#### `mod(x, y)`

<div class="nostroke_table"></div>

| **Description** | Alias for `x % y`. |
| **Example** | `mod(-7, 2)` |
| **Result** | `-1` |

#### `multiply(x, y)`

<div class="nostroke_table"></div>

| **Description** | Alias for `x * y`. |
| **Example** | `multiply(2, 3)` |
| **Result** | `6` |

#### `nextafter(x, y)`

<div class="nostroke_table"></div>

| **Description** | Return the next floating point value after `x` in the direction of `y`. |
| **Example** | `nextafter(1::float, 2::float)` |
| **Result** | `1.0000001` |

#### `pi()`

<div class="nostroke_table"></div>

| **Description** | Returns the value of pi. |
| **Example** | `pi()` |
| **Result** | `3.141592653589793` |

#### `pow(x, y)`

<div class="nostroke_table"></div>

| **Description** | Alias for `x ** y`. Always returns a `DOUBLE` value. |
| **Example** | `pow(2, 3)` |
| **Result** | `8.0` |

#### `power(x, y)`

<div class="nostroke_table"></div>

| **Description** | Alias for `x ** y`. Always returns a `DOUBLE` value. |
| **Example** | `power(2, 3)` |
| **Result** | `8.0` |

#### `radians(x)`

<div class="nostroke_table"></div>

| **Description** | Converts degrees to radians. |
| **Example** | `radians(90)` |
| **Result** | `1.5707963267948966` |

#### `random()`

<div class="nostroke_table"></div>

| **Description** | Returns a random number `x` in the range `0.0 <= x < 1.0`. |
| **Example** | `random()` |
| **Result** | various |

#### `round_even(v NUMERIC, s INTEGER)`

<div class="nostroke_table"></div>

| **Description** | Alias of `roundbankers(v, s)`. Round to `s` decimal places using the [_rounding half to even_ rule](https://en.wikipedia.org/wiki/Rounding#Rounding_half_to_even). Values `s < 0` are allowed. |
| **Example** | `round_even(24.5, 0)` |
| **Result** | `24.0` |

#### `roundbankers(v NUMERIC, s INTEGER)`

<div class="nostroke_table"></div>

| **Description** | Alias of `round_even(v, s)`. Round to `s` decimal places using the [_rounding half to even_ rule](https://en.wikipedia.org/wiki/Rounding#Rounding_half_to_even). Values `s < 0` are allowed. |
| **Example** | `roundbankers(24.5, 0)` |
| **Result** | `24.0` |

#### `round(v NUMERIC, s INTEGER)`

<div class="nostroke_table"></div>

| **Description** | Round to `s` decimal places. Exact halfway cases are rounded away from zero. Values `s < 0` are allowed. Use `round_even` or `roundbankers` for half-to-even rounding. |
| **Example** | `round(42.4332, 2)` |
| **Result** | `42.43` |

#### `setseed(x)`

<div class="nostroke_table"></div>

| **Description** | Sets the seed to be used for the random function. |
| **Example** | `setseed(0.42)` |

#### `sign(x)`

<div class="nostroke_table"></div>

| **Description** | Returns the sign of `x` as -1, 0, or 1. |
| **Example** | `sign(-349)` |
| **Result** | `-1` |

#### `signbit(x)`

<div class="nostroke_table"></div>

| **Description** | Returns whether the signbit is set or not. |
| **Example** | `signbit(-1.0)` |
| **Result** | `true` |

#### `sin(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the sin of `x`. |
| **Example** | `sin(pi() / 6)` |
| **Result** | `0.49999999999999994` |

#### `sinh(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the hyperbolic sine of `x`. |
| **Example** | `sinh(1)` |
| **Result** | `1.1752011936438014` |

#### `sqrt(x)`

<div class="nostroke_table"></div>

| **Description** | Returns the square root of the number. |
| **Example** | `sqrt(9)` |
| **Result** | `3` |

#### `subtract(x, y)`

<div class="nostroke_table"></div>

| **Description** | Alias for `x - y`. |
| **Example** | `subtract(2, 3)` |
| **Result** | `-1` |

#### `tan(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the tangent of `x`. |
| **Example** | `tan(pi() / 4)` |
| **Result** | `0.9999999999999999` |

#### `tanh(x)`

<div class="nostroke_table"></div>

| **Description** | Computes the hyperbolic tangent of `x`. |
| **Example** | `tanh(1)` |
| **Result** | `0.7615941559557649` |

#### `trunc(x)`

<div class="nostroke_table"></div>

| **Description** | Truncates the number. |
| **Example** | `trunc(17.4)` |
| **Result** | `17` |

#### `xor(x, y)`

<div class="nostroke_table"></div>

| **Description** | Bitwise XOR. |
| **Example** | `xor(17, 5)` |
| **Result** | `20` |
