import unittest
from unittest.mock import Mock

from crud import AnimalShelter
from dashboard_data import filter_animals, load_sample_data, normalize_records, selected_location


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.records = load_sample_data()

    def test_sample_records_are_available(self):
        self.assertEqual(len(self.records), 12)

    def test_all_records_returned(self):
        self.assertEqual(filter_animals(self.records, "All"), self.records)

    def test_dog_filter(self):
        dogs = filter_animals(self.records, "Dog")
        self.assertEqual(len(dogs), 7)
        self.assertTrue(all(row["animal_type"] == "Dog" for row in dogs))

    def test_unknown_filter_returns_empty_list(self):
        self.assertEqual(filter_animals(self.records, "Bird"), [])

    def test_uses_selected_row(self):
        self.assertEqual(selected_location(self.records, [1]), (30.285, -97.735))

    def test_no_rows(self):
        self.assertIsNone(selected_location([], []))

    def test_out_of_bounds_selection(self):
        self.assertIsNone(selected_location(self.records, [999]))

    def test_invalid_location(self):
        for invalid in ("91", "NaN", "inf", "", None):
            with self.subTest(invalid=invalid):
                self.assertIsNone(selected_location(
                    [{"location_lat": invalid, "location_long": "-97"}], [0]))

    def test_coordinate_boundaries(self):
        self.assertEqual(selected_location(
            [{"location_lat": 90, "location_long": -180}], [0]), (90, -180))

    def test_normalize_omits_database_id(self):
        self.assertNotIn("_id", normalize_records([{"_id": object(), "name": "Maple"}])[0])


class CrudTests(unittest.TestCase):
    def setUp(self):
        self.collection = Mock()
        self.client = {"animal_shelter": {"outcomes": self.collection}}
        self.shelter = AnimalShelter(client=self.client)

    def test_create(self):
        self.collection.insert_one.return_value.acknowledged = True
        self.assertTrue(self.shelter.create({"name": "Maple"}))
        self.collection.insert_one.assert_called_once_with({"name": "Maple"})

    def test_read(self):
        self.collection.find.return_value = iter([{"name": "Maple"}])
        self.assertEqual(self.shelter.read({}), [{"name": "Maple"}])

    def test_update(self):
        self.collection.update_one.return_value.matched_count = 1
        self.assertTrue(self.shelter.update({"animal_id": "DEMO001"}, {"name": "Maple"}))
        self.collection.update_one.assert_called_once_with(
            {"animal_id": "DEMO001"}, {"$set": {"name": "Maple"}})

    def test_update_missing_record(self):
        self.collection.update_one.return_value.matched_count = 0
        self.assertFalse(self.shelter.update({"animal_id": "none"}, {"name": "Maple"}))

    def test_delete(self):
        self.collection.delete_one.return_value.deleted_count = 1
        self.assertTrue(self.shelter.delete({"animal_id": "DEMO001"}))

    def test_delete_missing_record(self):
        self.collection.delete_one.return_value.deleted_count = 0
        self.assertFalse(self.shelter.delete({"animal_id": "none"}))

    def test_invalid_queries_do_not_call_database(self):
        with self.assertRaises(ValueError):
            self.shelter.create({})
        with self.assertRaises(ValueError):
            self.shelter.read(None)
        with self.assertRaises(ValueError):
            self.shelter.update({}, {"name": "Maple"})
        with self.assertRaises(ValueError):
            self.shelter.delete({})
        self.assertEqual(self.collection.mock_calls, [])


if __name__ == "__main__":
    unittest.main()
