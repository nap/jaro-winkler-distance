# Jaro Winkler Distance

<div align="center">

![PyPI - Version](https://img.shields.io/pypi/v/pyjarowinkler?style=flat-square)
![License](https://img.shields.io/github/license/nap/jaro-winkler-distance?style=flat-square)
![PyPI - Python Version](https://img.shields.io/pypi/pyversions/pyjarowinkler?style=flat-square)
![GitHub Actions Workflow Status](https://img.shields.io/github/actions/workflow/status/nap/jaro-winkler-distance/push.yaml?branch=main&style=flat-square)

</div>

Finds a non-euclidean distance or similarity between two strings.

Jaro and [Jaro-Winkler](https://www.census.gov/content/dam/Census/library/working-papers/1991/adrm/rr91-9.pdf) equations provide a score between two short strings where errors are more prone at the end of the string. Jaro's equation measure is the weighted sum of the percentage of matching and transposed characters from each string. Winkler's factor adds weight in Jaro's formula to increase the calculated measure when there is a sequence of characters (a prefix) in both strings.

This version is based on the [original C implementation of strcmp95](https://web.archive.org/web/20100227020019/http://www.census.gov/geo/msb/stand/strcmp.c) implementation and optionally normalize homoglyph (e.g.: Cyrillic `а` vs. Latin `a`).

 * Impact of the prefix is limited to 4 characters, as originally defined by Winkler.
 * Input strings are not modified beyond whitespace trimming.
 * In-word whitespace and characters case will **optionally** impact score.
 * Supports optional UTF-8 normalization and homoglyph sanitization.
 * Homoglyph sanitization maps look-alike glyphs to ASCII, removes the diacritics of Latin letters, and drops zero-width characters. ASCII characters are never remapped: `O` and `0` stay distinct.
 * Returns a floating point number rounded to the desired decimals (defaults to `2`) using Python's [`round`](https://docs.python.org/3/library/functions.html#round).
 * All functions raise `JaroDistanceError` if either argument is not a string, or if `scaling` is outside `[0.0, 0.25]`.
 * Consider usual [floating point arithmetic](https://docs.python.org/3/tutorial/floatingpoint.html#tut-fp-issues) characteristics when working with this module.

## Implementation

The complexity of this algorithm resides in finding the `matching` and `transposed` characters. That is because of the interpretation of what are the `matching` conditions and the definition of `transposed`. Definitions of those two will make the score vary between implementations of this algorithm.

Here is how `matching` and `transposed` are defined in this module:

* A character of the first string at position `N` is `matching` if found at position `N` or within `distance` on either side in the second string.
* The `distance` is calculated using the rounded down length of the longest string divided by two minus one.
* Characters in the first string are matched only once against characters of the second string.
* Two characters are `transposed` if they previously matched and aren't at the same position in the matching character subset.
* Decimals are rounded according to the scientific method.

### Example

Calculate the Jaro Winkler similarity ($sim_{w}$) between `PENNSYLVANIA` and `PENNCISYLVNIA`:

$$
s_{1}=\text{PENNSYLVANIA} \qquad\text{and}\qquad s_{2}=\text{PENNCISYLVNIA}
$$

```
    P E N N C I S Y L V N I A
  ┌-─────────────────────────
P │ 1          ╎
E │   1          ╎
N │     1          ╎
N │       1          ╎           Symbols '╎' represent the sliding windows
S │             1      ╎        boundary in the second string where we look
Y │               1      ╎           for the first string's character.
L │  ╎              1      ╎
V │    ╎              1                   d = 5 in this example.
A │      ╎                  1
N │        ╎            1
I │          ╎1
A │            ╎
```

$$
\begin{split}
   d &= \left\lfloor {\max(12, 13) \over 2} \right\rfloor - 1 \newline
     &= 5 \newline
\end{split}
\qquad
   \text{ and }
\qquad
\begin{split}
   |s_{1}| &= 12 \newline
   |s_{2}| &= 13 \newline
\end{split}
\qquad
   \text{ and }
\qquad
\begin{split}
   \ell &= 4 \newline
      m &= 11 \newline
      t &= 3 \newline
      p &= 0.1 \newline
\end{split}
$$

Considering the input parameters calculated above:

$$
\begin{split}
   sim_{j} &=\begin{cases}
               0 & \text{if } m = 0 \newline
               {1 \over 3} \times \left({m \over |s_{1}|} + {m \over |s_{2}|} + {{m - t} \over m} \right) & \text{otherwise}
             \end{cases} \newline
           &={1 \over 3} \times \left({11 \over 12} + {11 \over 13} + {{11 - 3} \over 11}\right) \newline
           &= 0.83003108003 \newline
\end{split}
\qquad
   \text{then}
\qquad
\begin{split}
   sim_{w} &= sim_{j} + \ell \times p \times (1 - sim_{j}) \newline
           &= 0.83003108003 + 4 \times 0.1 \times (1 - 0.83003108003) \newline
           &= 0.89801864801 \newline
\end{split}
$$

We found that the $\lceil sim_{w} \rceil$ is $0.9$.

## Benchmark

| Function | Minimum Time (1k runs of 10 pairs) |
| :--- | :--- |
| `get_jaro_distance(s1, s2)` | 0.0094s |
| `get_jaro_similarity(s1, s2)` | 0.0093s |
| `get_jaro_winkler_distance(s1, s2)` | 0.0108s |
| `get_jaro_winkler_similarity(s1, s2)` | 0.0106s |

Benchmarking ran with Python 3.13 on a MacBook Pro with an M5 Max chip running macOS 27.2. The benchmark test suite enforces a `0.012s` threshold — a 10% margin above the slowest observed result. As that threshold depends on the machine, the suite only runs when `BENCHMARK=true` is set.

### Comparison with other libraries

Time to compute one Jaro-Winkler similarity, in microseconds per pair, on the same machine and Python version. Lower is better.

| Library | Implementation | Names | 16 characters | 128 characters | 1,024 characters |
| :--- | :--- | ---: | ---: | ---: | ---: |
| `pyjarowinkler` 3.2.1 | Python | 1.4 | 2.2 | 13 | 114 |
| [`textdistance`](https://github.com/life4/textdistance) 4.6.3 | Python | 1.8 | 4.1 | 84 | 4,480 |
| [`jellyfish`](https://github.com/jamesturk/jellyfish) 1.3.0 | Rust | 0.22 | 0.44 | 6.2 | 187 |
| [`rapidfuzz`](https://github.com/rapidfuzz/RapidFuzz) 3.14.7 | C++ | 0.14 | 0.16 | 0.54 | 4.8 |

 * *Names* are ten pairs of similar names of 5 to 9 characters, such as `martha` and `marhta`.
 * The other columns are random lowercase strings of that length, each compared with a copy where about 10% of the characters were substituted, swapped or inserted.
 * `textdistance` ran with `external=False`, which selects its pure Python implementation.
 * Each figure is the minimum over repeated [`timeit`](https://docs.python.org/3/library/timeit.html) runs, calling each library with its default arguments.

This module is pure Python. `rapidfuzz` is 10 to 24 times faster. `jellyfish` is 5 to 6 times faster up to 16 characters and twice as fast at 128, but slower at 1,024.

## Usage

```python
from pyjarowinkler import distance

distance.get_jaro_similarity("PENNSYLVANIA", "PENNCISYLVNIA", decimals=12)
# 0.830031080031
distance.get_jaro_winkler_similarity("PENNSYLVANIA", "PENNCISYLVNIA", decimals=12)
# 0.898018648019
distance.get_jaro_distance("hello", "haloa", decimals=4)
# 0.2667
distance.get_jaro_similarity("hello", "haloa", decimals=2)
# 0.73
distance.get_jaro_winkler_distance("hello", "Haloa", scaling=0.1, norm_case=False)
# 0.4
distance.get_jaro_winkler_distance("hello", "HaLoA", scaling=0.1, norm_case=True)
# 0.24
distance.get_jaro_winkler_similarity("café", "cafe\u0301", norm_utf8=True)
# 1.0
distance.get_jaro_winkler_similarity("pаypal", "paypal", norm_ambiguous=True)
# 1.0
distance.get_jaro_winkler_similarity("hello", "haloa", decimals=2)
# 0.76
```

## Contribute

You need to have installed [`mise`](https://mise.jdx.dev/) on your system. Then, running the commands below will install `python`, `uv`, and `github-cli`.

Typical order of execution is as follow:

```shell
$ cd ./jaro-winkler-distance
$ mise install
$ uv venv
$ source .venv/bin/activate
$ uv pip install '.[dev]'
```

Other helpful commands:

* `uvx --python=3.12 python -m unittest discover -s tests/`
* `BENCHMARK=true uvx --python=3.12 python -m unittest discover -s tests/`
* `uvx ruff check`
* `uvx ruff format --check`
* `uvx mypy`
* `uvx coverage run -m unittest discover -s tests/`
* `uvx coverage report`

## Release

```shell
$ ./release.sh help
Usage: release.sh [help|major|minor|patch]
$ ./release.sh minor  # bump, tag and push main; the tag publishes to PyPI
```

Publishing runs in the [release workflow](.github/workflows/release.yaml) through
PyPI trusted publishing, which uploads [attestations](https://docs.pypi.org/attestations/)
along with the files. It needs a trusted publisher for `release.yaml` on PyPI (environment
`pypi`), and that environment in the repository settings.
