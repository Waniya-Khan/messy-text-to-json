
import unittest
from types import SimpleNamespace
from unittest.mock import patch, Mock

import extract


class RetryTest(unittest.TestCase):

    @patch("extract.genai.Client")
    @patch("extract.API_KEY", "test-api-key")
    def test_validation_retry(self, mock_client):

        # Create a fake Gemini client
        fake_client = Mock()
        mock_client.return_value = fake_client

        # First response is invalid, second is valid
        fake_client.models.generate_content.side_effect = [
            SimpleNamespace(text="This is not valid JSON"),
            SimpleNamespace(text='{"person_name": "Ali"}')
        ]

        # Run the extraction function
        result = extract.extract_information(
            "Ali has a meeting tomorrow"
        )

        # Check that the final result is correct
        self.assertEqual(result.person_name, "Ali")

        # Check that Gemini was called twice
        self.assertEqual(
            fake_client.models.generate_content.call_count, 2
        )

        # Check that the second request contains the validation error
        second_call = (
            fake_client.models.generate_content.call_args_list[1]
        )

        self.assertIn(
            "validation error",
            second_call.kwargs["contents"].lower()
        )

        print("\nValidation retry test passed!")


if __name__ == "__main__":
    unittest.main()
