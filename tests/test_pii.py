from txcat.pii import luhn_ok, mask_pii


def test_masks_valid_card():
    assert mask_pii("PAY 4111 1111 1111 1111 TASHKENT") == "PAY [CARD] TASHKENT"


def test_masks_card_with_dashes():
    assert mask_pii("PAY 4111-1111-1111-1111") == "PAY [CARD]"


def test_card_like_number_that_fails_luhn_is_not_called_a_card():
    assert "[CARD]" not in mask_pii("REF 1234 5678 9012 3456")


def test_luhn_known_values():
    assert luhn_ok("4111111111111111")
    assert not luhn_ok("4111111111111112")


def test_masks_email():
    assert mask_pii("PAY a.b@example.com NOW") == "PAY [EMAIL] NOW"


def test_masks_two_emails():
    assert mask_pii("a@x.uz to b@y.com") == "[EMAIL] to [EMAIL]"


def test_masks_phone():
    assert mask_pii("TO +998901234567") == "TO [PHONE]"


def test_masks_phone_with_spaces():
    assert mask_pii("TO +998 90 123 45 67") == "TO [PHONE]"


def test_leaves_plain_merchant_text_alone():
    assert mask_pii("KORZINKA 0042 TASHKENT") == "KORZINKA 0042 TASHKENT"


def test_empty_string():
    assert mask_pii("") == ""
