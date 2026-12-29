import copy, io, json, pathlib, plistlib, unittest, zipfile
from latest_normal import latest_normal
class LatestNormalTests(unittest.TestCase):
    def setUp(self):
        self.setup={"name":"Mirsa Setup","bundleIdentifier":"com.alaa.mirsa.setup","version":"2.2","versions":[{"version":"2.2","buildVersion":"4.63.2"}],"iconURL":"same"}
        z=io.BytesIO()
        with zipfile.ZipFile(z,"w") as a:
            a.writestr("Payload/Mirsa.app/Info.plist",plistlib.dumps({"CFBundleIdentifier":"com.alaa.mirsa","CFBundleVersion":"5.58.1","CFBundleShortVersionString":"2.3"}))
        self.ipa=z.getvalue()
        self.notes={k:"note "+k for k in ("ar","en","de","kmr","ckb")}
        self.rel={"tag_name":"2.3","body":json.dumps({"releaseNotes":self.notes}),"published_at":"2026-11-13T22:00:00Z","assets":[{"name":"Mirsa.ipa","size":len(self.ipa),"browser_download_url":"https://github.com/Alaaaya/Mirsa-iOS/releases/download/2.3/Mirsa.ipa"}]}
    def test_normal_advances_setup_untouched(self):
        old=copy.deepcopy(self.setup)
        out=latest_normal(self.setup,self.rel,self.ipa)
        self.assertEqual(self.setup,old)
        self.assertEqual(out["version"],"2.3")
        self.assertEqual(out["versions"][0]["buildVersion"],"5.58.1")
        self.assertEqual(out["versions"][0]["releaseNotes"],self.notes)
    def test_independent_source_metadata_is_not_inherited(self):
        self.setup.update(sourceURL="old-source", sourceSHA256="old-digest", license="old")
        self.setup["versions"][0].update(sourceURL="old-source", sourceSHA256="old-digest")
        out=latest_normal(self.setup,self.rel,self.ipa)
        self.assertNotIn("sourceURL",out)
        self.assertNotIn("sourceURL",out["versions"][0])
    def test_matching_source_metadata_propagates_without_changing_setup(self):
        metadata={"releaseNotes":self.notes,"license":"GPL-3.0",
                  "sourceURL":"https://github.com/Alaaaya/Mirsa-iOS/releases/download/2.3/Mirsa-2.3-source.tar.gz",
                  "sourceSHA256":"a"*64}
        self.rel["body"]=json.dumps(metadata)
        old=copy.deepcopy(self.setup)
        out=latest_normal(self.setup,self.rel,self.ipa)
        self.assertEqual(self.setup,old)
        for obj in (out,out["versions"][0]):
            self.assertEqual(obj["sourceURL"],metadata["sourceURL"])
            self.assertEqual(obj["sourceSHA256"],metadata["sourceSHA256"])
    def test_reject_source_for_another_release(self):
        self.rel["body"]=json.dumps({"releaseNotes":self.notes,"license":"GPL-3.0",
                  "sourceURL":"https://github.com/Alaaaya/Mirsa-iOS/releases/download/2.2/old.tar.gz","sourceSHA256":"a"*64})
        with self.assertRaises(AssertionError):latest_normal(self.setup,self.rel,self.ipa)
    def test_reject_bad_source_digest(self):
        self.rel["body"]=json.dumps({"releaseNotes":self.notes,"license":"GPL-3.0",
                  "sourceURL":"https://github.com/Alaaaya/Mirsa-iOS/releases/download/2.3/source.tar.gz","sourceSHA256":"invalid"})
        with self.assertRaises(AssertionError):latest_normal(self.setup,self.rel,self.ipa)
    def test_reject_wrong_short_version(self):
        self.rel["tag_name"]="2.4"
        with self.assertRaises(AssertionError): latest_normal(self.setup,self.rel,self.ipa)
    def test_reject_prerelease(self):
        self.rel["prerelease"]=True
        with self.assertRaises(AssertionError): latest_normal(self.setup,self.rel,self.ipa)
    def test_reject_downgrade(self):
        self.setup["version"]="2.4"
        with self.assertRaises(AssertionError): latest_normal(self.setup,self.rel,self.ipa)
    def test_real_markdown_body_361(self):
        body = pathlib.Path(__file__).with_name("fixtures").joinpath("release-3.6.1.md").read_text(encoding="utf-8")
        self.rel["tag_name"] = "3.6.1"
        self.rel["body"] = body
        self.rel["published_at"] = "2026-12-26T19:53:09Z"
        self.rel["assets"][0]["browser_download_url"] = "https://github.com/Alaaaya/Mirsa-iOS/releases/download/3.6.1/Mirsa.ipa"
        out = latest_normal(self.setup, self.rel, self.ipa)
        notes = out["versions"][0]["releaseNotes"]
        self.assertTrue(notes["ar"].startswith("مرسى 3.6.1"))
        self.assertTrue(notes["en"].startswith("Mirsa 3.6.1"))
        self.assertIn("الثيمات الفاتحة", notes["ar"])
        self.assertIn("New light themes", notes["en"])
        # Bilingual split: the two halves must not leak into each other.
        self.assertNotIn("New light themes", notes["ar"])
        self.assertNotIn("الثيمات الفاتحة", notes["en"])
        self.assertNotIn("---", notes["ar"])
        self.assertEqual(notes["kmr"], notes["en"])
        self.assertEqual(notes["ckb"], notes["en"])
        self.assertEqual(out["version"], "3.6.1")
        self.assertNotIn("sourceURL", out)
        self.assertNotIn("sourceURL", out["versions"][0])

    def test_markdown_body_without_horizontal_rule_splits_on_paragraph(self):
        self.rel["body"] = "مرسى 2.3: ملاحظات عربية.\n\nMirsa 2.3: English notes."
        out = latest_normal(self.setup, self.rel, self.ipa)
        notes = out["versions"][0]["releaseNotes"]
        self.assertEqual(notes["ar"], "مرسى 2.3: ملاحظات عربية.")
        self.assertEqual(notes["en"], "Mirsa 2.3: English notes.")

    def test_empty_and_missing_body_fall_back(self):
        for body in ("", None, "   "):
            self.rel["body"] = body
            out = latest_normal(self.setup, self.rel, self.ipa)
            notes = out["versions"][0]["releaseNotes"]
            self.assertEqual(notes["ar"], "مرسى 2.3")
            self.assertEqual(notes["en"], "Mirsa 2.3")
            self.assertEqual(notes["kmr"], "Mirsa 2.3")
            self.assertEqual(notes["ckb"], "Mirsa 2.3")

    def test_unexpected_body_does_not_crash(self):
        for body in ("{not json", "مرسى 2.3 — ملاحظات بلا ترجمة", "plain ascii notes"):
            self.rel["body"] = body
            out = latest_normal(self.setup, self.rel, self.ipa)
            notes = out["versions"][0]["releaseNotes"]
            self.assertIsInstance(notes, dict)
            self.assertTrue(all(isinstance(v, str) and v.strip() for v in notes.values()))
            self.assertTrue({"ar", "en", "kmr", "ckb"}.issubset(notes))

    def test_json_body_without_release_notes_uses_fallback(self):
        self.rel["body"] = json.dumps({"foo": "bar"})
        out = latest_normal(self.setup, self.rel, self.ipa)
        notes = out["versions"][0]["releaseNotes"]
        self.assertTrue(all(isinstance(v, str) and v.strip() for v in notes.values()))
        self.assertTrue({"ar", "en", "kmr", "ckb"}.issubset(notes))

if __name__=="__main__": unittest.main()
