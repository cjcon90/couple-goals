import pytest

from app import db as database
from app import plan
from app.errors import UserError
from app.plan import QUESTIONS, Plan


@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "plan.db")
    database.prepare(path)
    conn = database.connect(path)
    conn.executemany(
        "INSERT INTO people (id, name, email, password_hash) VALUES (?, ?, ?, '')",
        [(1, "Alex", "alex@example.com"), (2, "Sam", "sam@example.com")],
    )
    yield conn
    conn.close()


@pytest.fixture
def alex(db):
    return Plan(db, 1)


@pytest.fixture
def sam(db):
    return Plan(db, 2)


GOAL = {"who": "me", "points": "3", "when_kind": "by", "by_month": "12"}


def add(p, text, who="me", points=3, question="health", **when):
    form = {**GOAL, "text": text, "who": who, "points": str(points), **when}
    return p.save_answer(question, form)


def later(p, text, who, question="hobbies"):
    return p.add_later({**GOAL, "text": text, "who": who, "points": "4", "question": question})


def finish(*plans):
    for p in plans:
        for q in QUESTIONS:
            p.finish_question(q.key)


def promise(p, **texts):
    p.make_promises({int(k[1:]): v for k, v in texts.items()})


def test_only_the_last_question_is_not_a_goal():
    assert [q.help for q in QUESTIONS] == [False] * 8 + [True]


def test_steps_in_order(alex, sam):
    assert alex.next_step() == ("answer", "health")
    alex.finish_question("health")
    assert alex.next_step() == ("answer", "hobbies")
    run = add(alex, "Run a 10k")
    trip = add(alex, "Japan", "together", question="travel")
    finish(alex)
    assert alex.next_step() == ("waiting", None)
    finish(sam)
    assert sam.next_step() == ("swap", run)
    sam.rate(run, 4)
    assert sam.next_step() == ("imin", trip)
    sam.vote(trip, "in", 5)
    assert sam.next_step() == ("promises", None)
    sam.make_promises({})
    assert sam.next_step() == ("waiting", None)
    alex.make_promises({})
    assert alex.next_step() == ("settle", None)
    alex.draft({})
    assert sam.next_step() == ("draft", None)
    alex.settle()
    assert alex.next_step() == sam.next_step() == ("plan", None)


def test_two_people_with_no_goals_at_all_still_reach_the_plan(alex, sam):
    finish(alex, sam)
    alex.make_promises({})
    sam.make_promises({})
    sam.draft({})
    sam.settle()
    assert alex.next_step() == ("plan", None)


def test_other_persons_answers_are_refused_until_both_finish(alex, sam):
    secret = add(alex, "Secret")
    finish(alex)
    for look in (sam.theirs, sam.shared, sam.their_help, lambda: sam.rate(secret, 3)):
        with pytest.raises(plan.NotYet):
            look()
    finish(sam)
    assert [x["text"] for x in sam.theirs()] == ["Secret"]


def test_answers_can_change_until_both_finish_then_not(alex, sam):
    goal = add(alex, "Gym")
    finish(alex)
    alex.reopen_answers()
    alex.save_answer("health", {**GOAL, "text": "Gym, properly"}, goal)
    assert alex.mine()[0]["text"] == "Gym, properly"
    finish(alex, sam)
    with pytest.raises(UserError):
        add(alex, "Too late")
    with pytest.raises(UserError):
        alex.remove_answer(goal)
    alex.reopen_answers()
    assert alex.next_step()[0] != "answer"


def test_nobody_can_edit_or_remove_the_others_answer(alex, sam):
    goal = add(alex, "Gym")
    with pytest.raises(plan.NotFound):
        sam.save_answer("health", {**GOAL, "text": "Nope"}, goal)
    with pytest.raises(plan.NotFound):
        sam.remove_answer(goal)


@pytest.mark.parametrize(
    ("form", "expected"),
    [
        ({"when_kind": "often", "often_n": "1", "often_unit": "week"}, "Once a week"),
        ({"when_kind": "often", "often_n": "2", "often_unit": "month"}, "Twice a month"),
        ({"when_kind": "often", "often_n": "6", "often_unit": "year"}, "6 times a year"),
        ({"when_kind": "by", "by_month": "6"}, "By June"),
    ],
)
def test_when_reads_naturally(alex, form, expected):
    add(alex, "Thing", **form)
    assert plan.when(alex.mine()[0]) == expected


@pytest.mark.parametrize(
    "bad",
    [
        {"text": "  "},
        {"text": "x" * 201},
        {"points": "6"},
        {"points": ""},
        {"who": "them"},
        {"when_kind": "often", "often_n": "99", "often_unit": "week"},
        {"when_kind": "by", "by_month": "13"},
        {"when_kind": "whenever"},
    ],
)
def test_bad_answers_are_refused(alex, bad):
    with pytest.raises(UserError):
        alex.save_answer("health", {**GOAL, "text": "Gym", **bad})


def test_ideas_come_one_question_after_another(alex, sam):
    add(alex, "Japan", who="together", question="travel")
    add(alex, "Climb", who="together", question="health")
    finish(alex, sam)
    assert [x["text"] for x in sam.shared()] == ["Climb", "Japan"]


def test_help_answers_are_not_goals(alex, sam):
    alex.save_answer("each-other", {"text": "Cook on Tuesdays"})
    finish(alex, sam)
    assert alex.mine() == [] and sam.theirs() == []
    assert [h["text"] for h in sam.their_help()] == ["Cook on Tuesdays"]
    assert sam.next_step() == ("promises", None)


def test_points_add_up_and_the_authors_break_ties(alex, sam):
    a = add(alex, "Two then five", points=2)
    b = add(alex, "Four then three", points=4)
    c = add(alex, "Five then five", points=5)
    finish(alex, sam)
    for goal, points in ((a, 5), (b, 3), (c, 5)):
        sam.rate(goal, points)
    assert [(x["text"], x["total"]) for x in alex.mine()] == [
        ("Five then five", 10),
        ("Four then three", 7),
        ("Two then five", 7),
    ]


def test_authors_points_are_hidden_until_the_other_has_rated(alex, sam):
    goal = add(alex, "Gym", points=5)
    trip = add(alex, "Japan", "together", points=5)
    finish(alex, sam)
    assert sam.theirs()[0]["points_author"] is None and sam.theirs()[0]["total"] is None
    assert sam.idea(trip)["points_author"] is None
    sam.rate(goal, 2)
    assert (sam.theirs()[0]["points_author"], sam.theirs()[0]["total"]) == (5, 7)


def test_rating_or_voting_twice_replaces(alex, sam):
    goal = add(alex, "Gym", points=1)
    trip = add(alex, "Japan", "together", points=1)
    finish(alex, sam)
    sam.rate(goal, 5)
    sam.rate(goal, 2)
    sam.vote(trip, "in", 5)
    sam.vote(trip, "in", 3)
    assert sam.theirs()[0]["total"] == 3
    assert [x["total"] for x in sam.ours()] == [4]


def test_only_the_other_person_votes(alex, sam):
    trip = add(alex, "Japan", "together")
    finish(alex, sam)
    with pytest.raises(plan.NotFound):
        alex.vote(trip, "in", 5)


def test_same_as_mine_merges_and_puts_both_in(alex, sam):
    a = add(alex, "Japan", "together", points=5, when_kind="by", by_month="10")
    s = add(sam, "Go to Japan", "together", points=4)
    finish(alex, sam)
    sam.same_as_mine(a, s)
    assert [(x["text"], x["total"], plan.when(x)) for x in alex.ours()] == [
        ("Go to Japan", 9, "By December")
    ]
    assert alex.next_step()[0] == "promises", "Sam's copy needs no vote from Alex"


def test_up_to_three_promises_on_the_others_own_goals(alex, sam):
    goals = [add(alex, f"Goal {i}") for i in range(4)]
    trip = add(alex, "Japan", "together")
    own = add(sam, "Sam's goal")
    finish(alex, sam)
    with pytest.raises(UserError):
        sam.make_promises(dict.fromkeys(goals, "help"))
    for wrong in (trip, own):
        with pytest.raises(plan.NotFound):
            sam.make_promises({wrong: "help"})
    with pytest.raises(UserError):
        sam.make_promises({goals[0]: " "})
    sam.make_promises({goals[0]: "drive you"})
    assert [x["promise"] for x in alex.mine() if x["promise"]] == ["drive you"]


def to_settle(alex, sam):
    alex.make_promises({})
    sam.make_promises({})


def test_settle_maybes(alex, sam):
    ids = [add(alex, t, "together", points=4) for t in ("Dog", "Boat", "Shed")]
    finish(alex, sam)
    for i in ids:
        sam.vote(i, "maybe")
    to_settle(alex, sam)
    assert len(alex.maybes()) == 3
    sam.draft({f"maybe-{ids[0]}": "in", f"maybe-{ids[1]}": "out", f"maybe-{ids[2]}": "later"})
    assert [(x["text"], x["total"]) for x in alex.ours()] == [("Dog", 5)]
    assert [x["text"] for x in alex.maybes()] == ["Shed"]


def test_not_for_me_leaves_ours_and_can_be_kept(alex, sam):
    keep, lose = add(alex, "Choir", "together"), add(alex, "Boat", "together")
    finish(alex, sam)
    sam.vote(keep, "no")
    sam.vote(lose, "no")
    to_settle(alex, sam)
    alex.draft({f"keep-{keep}": "yes"})
    assert alex.ours() == []
    assert [x["text"] for x in alex.mine()] == ["Choir"]


def test_settle_can_decline_a_promise(alex, sam):
    gym = add(alex, "Gym")
    finish(alex, sam)
    sam.rate(gym, 3)
    alex.make_promises({})
    sam.make_promises({gym: "shout at you"})
    alex.draft({f"decline-{gym}": "yes"})
    assert alex.mine()[0]["promise"] is None


def test_both_settling_keeps_the_first(alex, sam):
    dog = add(alex, "Dog", "together")
    finish(alex, sam)
    sam.vote(dog, "maybe")
    to_settle(alex, sam)
    alex.draft({f"maybe-{dog}": "in"})
    sam.draft({f"maybe-{dog}": "out"})
    assert [x["text"] for x in sam.ours()] == ["Dog"]


def drafted(alex, sam):
    finish(alex, sam)
    to_settle(alex, sam)
    alex.draft({})


def settled(alex, sam):
    drafted(alex, sam)
    alex.settle()


NEW = {"text": "Run it together", "when_kind": "by", "by_month": "6"}


def points(p, goal_id):
    """Alex's points, then Sam's."""
    x = p.goal(goal_id)
    given = [x["points_author"], x["points_other"]]
    return given if x["author_id"] == 1 else given[::-1]


def test_going_over_the_plan_either_person_can_change_anything(alex, sam):
    gym = add(alex, "Gym")
    drafted(alex, sam)
    sam.change(gym, {**NEW, "whose": 1})
    assert [x["text"] for x in alex.mine()] == ["Run it together"]
    sam.set_status(gym, "dropped")
    assert [x["text"] for x in sam.dropped()] == ["Run it together"]
    sam.set_status(gym, "active")
    alex.settle()
    with pytest.raises(plan.NotFound):
        sam.change(gym, NEW)


def test_points_stay_with_the_person_when_a_goal_changes_hands(alex, sam):
    gym, trip = add(alex, "Gym", points=5), add(alex, "Japan", "together", points=4)
    finish(alex, sam)
    sam.rate(gym, 2)
    sam.vote(trip, "in", 3)
    alex.make_promises({})
    sam.make_promises({gym: "drive you"})
    alex.draft({})
    alex.change(gym, {**NEW, "whose": "both"})
    assert [(x["id"], x["promise"]) for x in sam.ours()] == [(gym, "drive you"), (trip, None)]
    alex.change(gym, {**NEW, "whose": 2})
    alex.change(trip, {**NEW, "whose": 2})
    assert [(x["id"], x["promise"]) for x in sam.mine()] == [(trip, None), (gym, None)]
    assert points(sam, gym) == [5, 2]
    assert points(sam, trip) == [4, 3]
    with pytest.raises(UserError):
        alex.change(gym, {**NEW, "whose": 3})


def test_a_settled_goal_cant_change_hands_without_asking(alex, sam):
    gym = add(alex, "Gym")
    settled(alex, sam)
    alex.change(gym, {**NEW, "whose": "both"})
    assert alex.ours() == []


def test_two_goals_become_one_with_the_higher_points(alex, sam):
    a, s = add(alex, "Run a 10k", points=5), add(sam, "Run a race", points=3, question="hobbies")
    finish(alex, sam)
    sam.rate(a, 4)
    alex.rate(s, 2)
    alex.make_promises({s: "come too"})
    sam.make_promises({})
    alex.draft({})
    alex.combine(a, s, NEW)
    [one] = sam.ours()
    assert (one["text"], one["question"], one["promise"]) == (NEW["text"], "health", "come too")
    assert one["author_id"] == 2, "Alex made the promise, so it's still to Sam"
    assert points(sam, one["id"]) == [5, 4]
    assert alex.mine() == alex.theirs() == alex.dropped() == []
    with pytest.raises(plan.NotFound):
        sam.combine(s, a, NEW)
    assert len(sam.ours()) == 1


def test_two_of_your_own_stay_yours(alex, sam):
    a, b = add(alex, "Run"), add(alex, "Run more")
    settled(alex, sam)
    alex.combine(a, b, NEW)
    assert [x["text"] for x in alex.mine()] == [NEW["text"]]
    assert alex.ours() == []


def test_afterwards_only_your_own_and_shared_goals_can_be_combined(alex, sam):
    a, s = add(alex, "Run"), add(sam, "Run")
    settled(alex, sam)
    waiting = later(alex, "Run together", "together")
    for other in (s, waiting):
        with pytest.raises(plan.NotFound):
            alex.combine(a, other, NEW)
    assert len(alex.mine()) == len(sam.mine()) == len(sam.new_ideas()) == 1


def test_afterwards_goals_can_be_done_dropped_restored_and_changed(alex, sam):
    gym = add(alex, "Gym")
    settled(alex, sam)
    for status in ("done", "dropped", "active"):
        alex.set_status(gym, status)
        assert alex.goal(gym)["status"] == status
    alex.change(gym, {"text": "Gym, less", "when_kind": "by", "by_month": "3"})
    assert (alex.goal(gym)["text"], plan.when(alex.goal(gym))) == ("Gym, less", "By March")
    with pytest.raises(plan.NotFound):
        sam.set_status(gym, "dropped")


def test_either_person_can_change_a_shared_goal(alex, sam):
    trip = add(alex, "Japan", "together")
    finish(alex, sam)
    sam.vote(trip, "in", 5)
    to_settle(alex, sam)
    alex.draft({})
    alex.settle()
    sam.set_status(trip, "done")
    assert alex.goal(trip)["status"] == "done"


def test_a_new_shared_idea_after_the_plan_asks_the_other_person(alex, sam):
    settled(alex, sam)
    new = later(alex, "Kayak", "together")
    assert alex.ours() == []
    assert alex.next_step() == ("plan", None)
    assert sam.new_ideas()[0]["id"] == new
    sam.vote(new, "in", 2)
    assert [x["total"] for x in alex.ours()] == [6]


def test_nothing_after_the_plan_works_before_it(alex, sam):
    gym = add(alex, "Gym")
    with pytest.raises(plan.NotYet):
        alex.set_status(gym, "done")
    with pytest.raises(plan.NotYet):
        later(alex, "Kayak", "me")
    with pytest.raises(plan.NotYet):
        alex.draft({})
    finish(alex, sam)
    to_settle(alex, sam)
    with pytest.raises(plan.NotYet):
        alex.settle()


def test_both_saying_same_as_mine_leaves_one_copy(alex, sam):
    a = add(alex, "Japan", "together", points=5)
    s = add(sam, "Go to Japan", "together", points=4)
    finish(alex, sam)
    sam.same_as_mine(a, s)
    alex.same_as_mine(s, a)
    assert [(x["text"], x["total"]) for x in alex.ours()] == [("Go to Japan", 9)]


def test_changing_your_mind_after_same_as_mine_asks_the_other_person(alex, sam):
    a = add(alex, "Japan", "together")
    s = add(sam, "Go to Japan", "together")
    finish(alex, sam)
    sam.same_as_mine(a, s)
    sam.vote(a, "no")
    assert alex.next_step() == ("imin", s)


def test_a_late_idea_hides_its_points_and_can_wait_as_a_maybe(alex, sam):
    settled(alex, sam)
    new = later(alex, "Kayak", "together")
    assert sam.new_ideas()[0]["points_author"] is None
    sam.vote(new, "maybe")
    assert [x["text"] for x in alex.maybes()] == ["Kayak"]
    alex.decide(new, "in")
    assert [x["total"] for x in sam.ours()] == [5]


def test_a_late_idea_turned_down_can_be_kept_as_just_me(alex, sam):
    settled(alex, sam)
    new = later(alex, "Kayak", "together")
    sam.vote(new, "no")
    assert [x["text"] for x in alex.dropped()] == ["Kayak"]
    assert sam.dropped() == []
    alex.set_status(new, "active")
    assert [x["text"] for x in alex.mine()] == ["Kayak"]
    assert alex.ours() == []


def test_a_goal_added_later_can_still_be_given_points(alex, sam):
    settled(alex, sam)
    new = later(alex, "Learn to whistle", "me")
    sam.rate(new, 5)
    assert alex.mine()[0]["total"] == 9


@pytest.mark.parametrize("question", ["", "nope", "each-other"])
def test_a_goal_added_later_needs_a_category(alex, sam, question):
    settled(alex, sam)
    with pytest.raises(UserError):
        later(alex, "Kayak", "me", question)
    assert later(alex, "Kayak", "me") and alex.mine()[0]["question"] == "hobbies"
