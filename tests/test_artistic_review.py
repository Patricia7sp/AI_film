"""Director decisions against simulated evaluation results."""

import unittest

from open3d_implementation.core.artistic_review import (
    ReviewTarget,
    decide,
    director_prompt,
)

IMAGE = ReviewTarget("image", "a" * 64, "b" * 64)
VIDEO = ReviewTarget("video", "c" * 64, "b" * 64, 4.0, True)


def passed(target):
    return {
        "findings": [
            {
                "criterion": code,
                "verdict": "pass",
                "observation": "Conferido na mídia e nas referências.",
                "correction": "",
                "timestamps": [1.0] if code in {"motion", "audio", "editing"} else [],
            }
            for code in target.criteria
        ]
    }


def review(target, report, **overrides):
    policy = {
        "technical_passed": True,
        "current_artifact_sha256": target.artifact_sha256,
        "current_brief_sha256": target.brief_sha256,
        "regeneration_authorized": True,
    }
    return decide(target, report, **(policy | overrides))


class ArtisticReviewTest(unittest.TestCase):
    def test_approves_complete_still_or_video(self):
        for target in (IMAGE, VIDEO):
            with self.subTest(stage=target.stage):
                decision = review(target, passed(target))
                self.assertEqual(decision.action, "approve")
                self.assertEqual(decision.target, target)

    def test_rejection_drives_a_scoped_revision_and_new_review(self):
        report = passed(IMAGE)
        correction = "Explicitar o apoio traseiro e preservar o figurino."
        report["findings"][2].update(verdict="fail", correction=correction)
        revision = review(IMAGE, report)
        self.assertEqual(revision.action, "regenerate")
        self.assertEqual(revision.findings[2].correction, correction)
        revised_image = ReviewTarget("image", "d" * 64, IMAGE.brief_sha256)
        self.assertEqual(review(revised_image, passed(revised_image)).action, "approve")
        self.assertEqual(
            review(IMAGE, report, regeneration_authorized=False).action, "blocked"
        )

    def test_incomplete_or_unknown_review_blocks_approval(self):
        report = passed(IMAGE)
        report["findings"][1]["verdict"] = "uncertain"
        self.assertEqual(review(IMAGE, report).action, "blocked")
        report["findings"].pop()
        self.assertEqual(review(IMAGE, report).action, "blocked")
        self.assertEqual(review(IMAGE, ["invalid"]).action, "blocked")

    def test_video_requires_artistic_evidence_at_valid_times(self):
        report = passed(VIDEO)
        motion = next(item for item in report["findings"] if item["criterion"] == "motion")
        for evidence in ([], [True], [4.01], [float("nan")]):
            with self.subTest(evidence=evidence):
                motion["timestamps"] = evidence
                self.assertEqual(review(VIDEO, report).action, "blocked")

    def test_binds_approval_to_current_artifact_direction_and_technical_qa(self):
        report = passed(IMAGE)
        for overrides in (
            {"current_artifact_sha256": "e" * 64},
            {"current_brief_sha256": "e" * 64},
            {"technical_passed": False},
        ):
            with self.subTest(overrides=overrides):
                self.assertEqual(review(IMAGE, report, **overrides).action, "blocked")

    def test_final_cut_includes_editing_and_audio_where_applicable(self):
        cut = ReviewTarget("cut", "f" * 64, IMAGE.brief_sha256, 12.0, True)
        self.assertIn("editing", cut.criteria)
        self.assertIn("audio", cut.criteria)
        self.assertIn("storyboard", director_prompt(cut, "Apresentar a ação principal."))
        self.assertEqual(review(cut, passed(cut)).action, "approve")


if __name__ == "__main__":
    unittest.main()
