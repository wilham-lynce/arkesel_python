=====
Usage
=====

You need an Arkesel account and an API key. Create the key under **SMS API**
in the Arkesel dashboard. Pass it to the client, or set the
``ARKESEL_API_KEY`` environment variable.

.. code-block:: python

    from arkesel_python import ArkeselClient

    client = ArkeselClient(api_key="your-key")

Methods
-------

All methods return Arkesel's JSON response as a dict and raise
``ArkeselAPIError`` when Arkesel answers with an HTTP error.

SMS
  * ``send_sms(sender, message, recipients, scheduled_date=None, callback_url=None, sandbox=None, use_case=None)``
  * ``send_template_sms(sender, message, recipients, scheduled_date=None, callback_url=None, use_case=None)``:
    ``recipients`` maps each number to its placeholder values, and the
    message uses ``<%name%>`` style placeholders.
  * ``send_group_sms(sender, group_name, message)``

Reports and balance
  * ``get_balance()``
  * ``get_sms_details(sms_id)``
  * ``get_message_reports(msg_ids)``: up to 1000 IDs at once.

Contacts
  * ``create_contact_group(group_name)``
  * ``add_contacts_to_group(group_name, contacts)``: phone number strings or
    ``{"phone_number": ...}`` dicts.

Voice SMS
  * ``send_voice_sms(voice_file, recipients, voice_id=None, retry=None, callback_url=None)``:
    ``voice_file`` is a path or an open binary file.

One-time passwords
  * ``generate_otp(number, sender_id, message, expiry=5, length=6, medium="sms", type="numeric")``:
    the message must contain ``%otp_code%``.
  * ``verify_otp(number, code)``

Delivery callbacks
  * ``verify_webhook_signature(query_params, timestamp, signature_header, secret)``
    returns ``True`` when a callback really came from Arkesel.

See the README for worked examples.

The 0.1 classes
---------------

``ArkeselSMS``, ``SmsInfo``, ``ArkeselOtp`` and ``Contacts`` still work with
their 0.1 method names (``sendSms``, ``scheduledSms``, ``webhookSms``,
``sandBox``, ``voice_sms``, ``send_group_sms``, ``smsBalance``,
``smsDetails``, ``sendOtp``, ``verifyOtp``, ``create_contact_group``,
``add_contact_to_group``). They return the response body without raising,
as before.
