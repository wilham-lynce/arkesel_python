=======
History
=======

0.2.0 (unreleased)
------------------

* New ``ArkeselClient`` with an explicit API key (or ``ARKESEL_API_KEY``),
  request timeouts and an ``ArkeselAPIError`` for HTTP errors.
* Covers Arkesel's current SMS v2 API: template (personalised) SMS, batch
  delivery reports, the ``use_case`` field for Nigerian traffic.
* Voice SMS now uploads the audio file as Arkesel expects; 0.1 sent the
  file path as JSON, which did not work.
* ``verify_webhook_signature`` checks Arkesel's signed delivery callbacks.
* Importing the package no longer fails when no API key is set.
* Runtime dependencies cut to ``requests``; ``python-dotenv`` is an optional
  extra. Dropped the unused ``numpy``, ``vcrpy`` and ``Click`` dependencies
  and the placeholder command-line script.
* Packaging moved to ``pyproject.toml``; supports Python 3.10 to 3.14.
* Real unit tests with faked HTTP, run on GitHub Actions instead of Travis.
* The 0.1 classes and method names keep working.

0.1.0 (2021-08-13)
------------------

* First release on PyPI.
