import unittest


from cimos_control.text_safe_zone import MAX_CHARS_PER_LINE, wrap_for_safe_zone


class TextSafeZoneTest(unittest.TestCase):
    def test_wraps_caption_into_safe_width_lines(self):
        caption = "Three practical workflows for creators building a real media business"

        wrapped = wrap_for_safe_zone(caption)

        self.assertGreater(wrapped.count("\n"), 0)
        self.assertTrue(all(len(line) <= MAX_CHARS_PER_LINE for line in wrapped.split("\n")))
