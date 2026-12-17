import unittest
from axiom.evidence import validate_video,parse_captions,make_chunks,normalize_segments,duration_seconds,fingerprint,video_url
from axiom.errors import AxiomError
from axiom.providers import video_output

class EvidenceTests(unittest.TestCase):
    def test_urls(self):
        for u in ["abcdefghijk","https://youtu.be/abcdefghijk","https://www.youtube.com/watch?v=abcdefghijk","https://www.youtube.com/shorts/abcdefghijk"]:
            self.assertEqual(validate_video(u),"abcdefghijk")
        for u in ["http://127.0.0.1","https://youtube.com.evil.com/watch?v=abcdefghijk","https://fake@youtube.com/watch?v=abcdefghijk","https://youtu.be:1234/abcdefghijk","https://youtu.be/abcdefghijk/evil"]:
            with self.assertRaises(AxiomError):validate_video(u)
        self.assertEqual(video_url("abcdefghijk",42.9),"https://www.youtube.com/watch?v=abcdefghijk&t=42s")
    def test_timestamps(self):
        for fmt,text in [("srt","1\n00:00:01,500 --> 00:00:04,000\nHello Hindi नमस्ते"),("vtt","WEBVTT\n\n00:01.500 --> 00:04.000\nHello Hindi नमस्ते")]:
            s=parse_captions(text,fmt,20)[0];self.assertEqual(s.start,1.5);self.assertEqual(s.end,4);self.assertIn("नमस्ते",s.text)
    def test_invalid(self):
        for x in [[{"start":0,"end":100,"text":"x"}],[{"start":2,"end":1,"text":"x"}],[{"start":float("nan"),"end":3,"text":"x"}],[{"start":True,"end":2,"text":"x"}],{}]:
            with self.assertRaises(AxiomError):normalize_segments(x,10)
    def test_dedup_and_chunk(self):
        r={"start":1,"end":4,"text":"one"}
        rows=normalize_segments([r,r,{"start":5,"end":8,"text":"two"},{"start":45,"end":49,"text":"three"}],60)
        items=make_chunks(rows);self.assertEqual(len(items),2);self.assertEqual(items[0].text,"one two")
        self.assertRaises(AxiomError,make_chunks,rows,1)
    def test_duration(self):
        self.assertEqual(duration_seconds("PT1M20S"),80)
        self.assertEqual(duration_seconds("PT2H3M"),7380)
        with self.assertRaises(AxiomError):duration_seconds("bad")
    def test_fingerprint(self):
        self.assertEqual(fingerprint("abc","caption","same","model"),fingerprint("abc","caption","same","model"))
        self.assertNotEqual(fingerprint("abc","caption","same","model"),fingerprint("abc","caption","other","model"))
    def test_video_output(self):
        d={"status":"completed","steps":[{"type":"model_output","content":[{"type":"text","text":'{"segments":[{"start":1,"end":2,"text":"x"}]}'}]}]}
        self.assertEqual(video_output(d)[0]["text"],"x")
        with self.assertRaises(AxiomError):video_output({"status":"failed"})
