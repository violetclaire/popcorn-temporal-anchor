# langchain-popcorn: publish checklist

Prepared 2026-11-29 at Violet's order. Nothing below has been published,
filed, or submitted. The package is built and verified; the remaining
steps are the ones only Violet can do.

## What is ready (verified 2026-11-29)

- Package: langchain-popcorn 0.1.0, at ~/workspace/framework-packages/langchain-popcorn/
- License: POPCORN Read-and-Use Terms v1.2 (LicenseRef-POPCORN-Read-and-Use-Terms),
  LICENSE file inside both release files.
- Unit tests: 12 passed.
- Live check: the five free tools load in LangChain and the catalog tool
  returned the live catalog from https://767-2676.com.
- Release files built:
  - dist/langchain_popcorn-0.1.0.tar.gz
  - dist/langchain_popcorn-0.1.0-py3-none-any.whl
- Metadata points at her public repo:
  https://github.com/violetclaire/popcorn-temporal-anchor
- The two paid tools (signed time, witness) ship only behind an explicit
  developer opt-in flag that defaults off. No paid call is made by the
  free tools.

## Steps left, in order (all Violet's)

1. Public GitHub home for the package code. The metadata already names
   violetclaire/popcorn-temporal-anchor. Either the package folder is
   pushed into that repo, or a new repo is created for it. Her word
   decides which.
2. A PyPI account in her name (pypi.org). Publishing needs an API token
   from that account. The token goes through the secure vault card,
   never through chat.
3. Her approval of the exact LangChain listing text, drafted at
   ~/workspace/framework-packages/langchain-listing-draft.md. Nothing is
   filed with LangChain before she approves that text word for word.

After those three, Scout uploads the two release files to PyPI and the
package is installable with: pip install langchain-popcorn
