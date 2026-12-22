import unittest

from fastapi.testclient import TestClient

from src.app import activities, app


class ActivitySignupAndUnregisterTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.original_participants = activities["Soccer Team"]["participants"]
        activities["Soccer Team"]["participants"] = [
            "student@mergington.edu",
            "another@mergington.edu",
        ]

    def tearDown(self):
        activities["Soccer Team"]["participants"] = self.original_participants

    def test_signup_is_visible_in_uncached_activity_response(self):
        signup_response = self.client.post(
            "/activities/Soccer%20Team/signup",
            params={"email": "newstudent@mergington.edu"},
        )

        self.assertEqual(signup_response.status_code, 200)

        activities_response = self.client.get("/activities")

        self.assertEqual(activities_response.headers["cache-control"], "no-store")
        self.assertIn(
            "newstudent@mergington.edu",
            activities_response.json()["Soccer Team"]["participants"],
        )

    def test_signup_rejects_duplicate_student_without_changing_participants(self):
        participants_before = activities["Soccer Team"]["participants"].copy()

        response = self.client.post(
            "/activities/Soccer%20Team/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Student is already signed up")
        self.assertEqual(
            activities["Soccer Team"]["participants"],
            participants_before,
        )

    def test_signup_rejects_unknown_activity(self):
        response = self.client.post(
            "/activities/Unknown%20Activity/signup",
            params={"email": "newstudent@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")
        self.assertEqual(
            activities["Soccer Team"]["participants"],
            ["student@mergington.edu", "another@mergington.edu"],
        )

    def test_unregister_removes_student(self):
        response = self.client.delete(
            "/activities/Soccer%20Team/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Unregistered student@mergington.edu from Soccer Team"},
        )
        self.assertEqual(
            activities["Soccer Team"]["participants"],
            ["another@mergington.edu"],
        )

    def test_unregister_rejects_student_not_signed_up_without_changing_participants(self):
        participants_before = activities["Soccer Team"]["participants"].copy()

        response = self.client.delete(
            "/activities/Soccer%20Team/signup",
            params={"email": "missing@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Student is not signed up")
        self.assertEqual(
            activities["Soccer Team"]["participants"],
            participants_before,
        )

    def test_unregister_rejects_unknown_activity_without_changing_participants(self):
        participants_before = activities["Soccer Team"]["participants"].copy()

        response = self.client.delete(
            "/activities/Unknown%20Activity/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")
        self.assertEqual(
            activities["Soccer Team"]["participants"],
            participants_before,
        )


if __name__ == "__main__":
    unittest.main()
