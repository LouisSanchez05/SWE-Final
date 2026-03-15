from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Club, Officers

User = get_user_model()


class AuthenticationTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser",
            email="test@gmail.com",
            password="password123"
        )

    # Test 1: profile page should require login
    def test_profile_requires_login(self):
        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, 302)

    # Test 2: logged in user can access profile page
    def test_profile_accessible_when_logged_in(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, 200)

    # Test 3: club list should require login
    def test_club_list_requires_login(self):
        response = self.client.get(reverse("club_list"))
        self.assertEqual(response.status_code, 302)

    # Test 4: logged in user can access club list
    def test_club_list_accessible_when_logged_in(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("club_list"))
        self.assertEqual(response.status_code, 200)

    # Test 5: create club page should require login
    def test_create_club_requires_login(self):
        response = self.client.get(reverse("create_club"))
        self.assertEqual(response.status_code, 302)


class ModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="officeruser",
            email="officer@gmail.com",
            password="password123"
        )

    # Test 6: club model should save correctly
    def test_create_club_model(self):
        club = Club.objects.create(
            name="Chess Club",
            description="A club for chess players"
        )
        self.assertEqual(club.name, "Chess Club")
        self.assertEqual(club.description, "A club for chess players")

    # Test 7: officer model should save correctly
    def test_create_officer_model(self):
        club = Club.objects.create(
            name="Debate Club",
            description="A club for debate"
        )
        officer = Officers.objects.create(
            club=club,
            user=self.user,
            position="President"
        )
        self.assertEqual(officer.club, club)
        self.assertEqual(officer.user, self.user)
        self.assertEqual(officer.position, "President")


class ClubViewTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="clubuser",
            email="club@gmail.com",
            password="password123"
        )

    # Test 8: creating a club should also create an officer record
    def test_create_club_creates_club_and_officer(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("create_club"), {
            "name": "Music Club",
            "description": "A club for music lovers",
            "officer_position": "President"
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Club.objects.count(), 1)
        self.assertEqual(Officers.objects.count(), 1)

        club = Club.objects.first()
        officer = Officers.objects.first()

        self.assertEqual(club.name, "Music Club")
        self.assertEqual(officer.user, self.user)
        self.assertEqual(officer.club, club)
        self.assertEqual(officer.position, "President")


class ViewClubTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="viewer",
            email="viewer@gmail.com",
            password="password123"
        )
        self.club = Club.objects.create(
            name="Art Club",
            description="A club for art students"
        )

    # Test 9: view club page should require login
    def test_view_club_requires_login(self):
        response = self.client.get(reverse("view_club", args=[self.club.id]))
        self.assertEqual(response.status_code, 302)

    # Test 10: logged in user can access view club page
    def test_view_club_accessible_when_logged_in(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("view_club", args=[self.club.id]))
        self.assertEqual(response.status_code, 200)

    # Test 11: invalid club id should return 404
    def test_view_club_returns_404_for_invalid_id(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("view_club", args=[9999]))
        self.assertEqual(response.status_code, 404)


class EditClubPermissionTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.officer_user = User.objects.create_user(
            username="officer",
            email="officer@gmail.com",
            password="password123"
        )
        self.normal_user = User.objects.create_user(
            username="normaluser",
            email="normal@gmail.com",
            password="password123"
        )
        self.club = Club.objects.create(
            name="Science Club",
            description="A club for science students"
        )
        Officers.objects.create(
            club=self.club,
            user=self.officer_user,
            position="President"
        )

    # Test 12: officer can access edit club page
    def test_officer_can_access_edit_club(self):
        self.client.force_login(self.officer_user)
        response = self.client.get(reverse("edit_club", args=[self.club.id]))
        self.assertEqual(response.status_code, 200)

    # Test 13: non-officer cannot access edit club page
    def test_non_officer_cannot_access_edit_club(self):
        self.client.force_login(self.normal_user)
        with self.assertRaises(PermissionError):
            self.client.get(reverse("edit_club", args=[self.club.id]))