import unittest
from collections import Counter
from models.teacher import Teacher
from models.subject import Subject
from models.room import Room
from models.section import Section
from solver.cp_sat_solver import TimetableSolver


def fixture(weekly_cap=4, locks=None):
    teachers = [Teacher("T1", "Synthetic teacher", "AI", ["S1"], max_hours_per_day=2, max_hours_per_week=weekly_cap)]
    subjects = [Subject("S1", "Algorithms", "AI", weekly_hours=2)]
    rooms = [Room("R1")]
    sections = [Section("A", "AI", ["S1"]), Section("B", "AI", ["S1"])]
    return TimetableSolver(teachers, subjects, rooms, sections, ["Mon", "Tue"], 3, locked_entries=locks)


class SolverTests(unittest.TestCase):
    def test_weekly_hours_and_no_clashes(self):
        ok, entries, stats = fixture().solve()
        self.assertTrue(ok, stats)
        self.assertEqual(Counter(e.section_id for e in entries), {"A": 2, "B": 2})
        self.assertEqual(len({(e.teacher_id, e.day, e.period) for e in entries}), 4)
        self.assertEqual(len({(e.room_id, e.day, e.period) for e in entries}), 4)
        self.assertEqual(len({(e.section_id, e.day, e.period) for e in entries}), 4)
        self.assertTrue(all(count <= 2 for count in Counter((e.teacher_id, e.day) for e in entries).values()))

    def test_teacher_weekly_limit_makes_overload_infeasible(self):
        ok, entries, stats = fixture(weekly_cap=3).solve()
        self.assertFalse(ok, stats)
        self.assertEqual(entries, [])

    def test_exact_locked_entry_is_preserved(self):
        lock = {"section_id": "A", "subject_id": "S1", "teacher_id": "T1", "room_id": "R1", "day": "Mon", "period": 3}
        ok, entries, stats = fixture(locks=[lock]).solve()
        self.assertTrue(ok, stats)
        pinned = [e for e in entries if e.is_locked]
        self.assertEqual(len(pinned), 1)
        self.assertEqual({k: getattr(pinned[0], k) for k in lock}, lock)

    def test_invalid_locked_entry_is_not_silently_dropped(self):
        lock = {"section_id": "A", "subject_id": "S1", "teacher_id": "missing", "room_id": "R1", "day": "Mon", "period": 3}
        ok, entries, stats = fixture(locks=[lock]).solve()
        self.assertFalse(ok)
        self.assertEqual(entries, [])
        self.assertEqual(stats.get("status"), "INVALID_LOCK")


if __name__ == "__main__":
    unittest.main()
