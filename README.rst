==============
arkesel_python
==============

.. image:: https://img.shields.io/pypi/v/arkesel_python.svg
        :target: https://pypi.python.org/pypi/arkesel_python

.. image:: https://github.com/ArkeselDev/arkesel_python/actions/workflows/tests.yml/badge.svg
        :target: https://github.com/ArkeselDev/arkesel_python/actions/workflows/tests.yml

.. image:: https://readthedocs.org/projects/arkesel-python/badge/?version=latest
        :target: https://arkesel-python.readthedocs.io/en/latest/?version=latest
        :alt: Documentation Status

Python client for the `Arkesel <https://arkesel.com>`_ messaging API: send
SMS (plain, scheduled, personalised, to contact groups), voice SMS and
one-time passwords, check delivery reports and your balance, and verify
Arkesel's signed delivery callbacks.

* Free software: MIT license
* Python 3.10 or newer, one dependency (``requests``)
* Library docs: https://arkesel-python.readthedocs.io
* Arkesel API docs: https://developers.arkesel.com

Install
-------

.. code-block:: console

    $ pip install arkesel_python

To have the client read your key from a ``.env`` file, install the extra:
``pip install "arkesel_python[dotenv]"``.

Quick start
-----------

Create an API key under **SMS API** in your Arkesel dashboard, then:

.. code-block:: python

    from arkesel_python import ArkeselClient, ArkeselAPIError

    client = ArkeselClient(api_key="your-key")  # or set ARKESEL_API_KEY

    # Send an SMS (numbers in international format)
    client.send_sms("MyShop", "Your order is ready", ["233540000000"])

    # Test for free: sandbox messages are never delivered or billed
    client.send_sms("MyShop", "Test", ["233540000000"], sandbox=True)

    # Schedule it, and get delivery reports at your own URL
    client.send_sms(
        "MyShop", "Happy new year!", ["233540000000"],
        scheduled_date="2026-12-31 11:59 PM",
        callback_url="https://example.com/arkesel/delivery",
    )

    # One message per person, with placeholders
    client.send_template_sms(
        "MyShop", "Hi <%name%>, your balance is <%amount%>",
        {"233540000000": {"name": "Ama", "amount": "GHS 20"}},
    )

    # One-time passwords
    client.generate_otp("233540000000", "MyShop", "Your code is %otp_code%")
    client.verify_otp("233540000000", "123456")

    # Voice SMS from an audio file
    client.send_voice_sms("greeting.mp3", ["233540000000"])

    # Balance and delivery reports
    client.get_balance()
    client.get_sms_details("f3be70c1-3545-4677-b607-6b5f32202652")
    client.get_message_reports(["f3be70c1-3545-4677-b607-6b5f32202652"])

    # Contact groups
    client.create_contact_group("Customers")
    client.add_contacts_to_group("Customers", ["233540000000"])
    client.send_group_sms("MyShop", "Customers", "We are open on Sunday")

Errors
------

Every method returns Arkesel's JSON response as a dict. When Arkesel answers
with an error (401 bad key, 402 low balance, 422 validation error...), the
client raises ``ArkeselAPIError`` with ``status_code``, ``message`` and the
full ``body``:

.. code-block:: python

    try:
        client.send_sms("MyShop", "Hello", ["233540000000"])
    except ArkeselAPIError as error:
        print(error.status_code, error.message)

Requests time out after 30 seconds by default (``ArkeselClient(timeout=...)``).

Verifying delivery callbacks
----------------------------

Arkesel signs SMS and voice SMS callbacks. Check the signature before you
trust a callback:

.. code-block:: python

    from arkesel_python import verify_webhook_signature

    ok = verify_webhook_signature(
        query_params=dict(request.args),
        timestamp=request.headers["X-Arkesel-Webhook-Timestamp"],
        signature_header=request.headers["X-Arkesel-Webhook-Signature"],
        secret=WEBHOOK_SECRET,
    )

Upgrading from 0.1
------------------

The 0.1 classes (``ArkeselSMS``, ``SmsInfo``, ``ArkeselOtp``, ``Contacts``)
and their method names still work and still return the JSON response
without raising. Two things changed:

* Importing the package no longer fails when ``ARKESEL_API_KEY`` is missing.
  The error now comes when you create a client without a key.
* ``python-dotenv`` is no longer installed by default. Install
  ``arkesel_python[dotenv]`` if you keep your key in a ``.env`` file.

New code should use ``ArkeselClient``.
