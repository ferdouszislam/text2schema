from t2s.ddl import parse_ddl
from t2s.eval.semantic import each_pair, head, semantic_check, sentences, supported

TEXT = (
    "Users have a user ID, name and email. Posts have a title and content. "
    "Users can comment on posts; a comment has content and a comment time."
)
GOLD = parse_ddl("""
CREATE TABLE users (user_id INT PRIMARY KEY, name TEXT, email TEXT);
CREATE TABLE posts (post_id INT PRIMARY KEY, title TEXT, content TEXT);
CREATE TABLE comments (comment_id INT PRIMARY KEY, user_id INT, post_id INT, content TEXT,
  comment_time TEXT, FOREIGN KEY (user_id) REFERENCES users(user_id),
  FOREIGN KEY (post_id) REFERENCES posts(post_id));
""")


def checks(ddl: str, text: str = TEXT) -> set[str]:
    return {f.check for f in semantic_check(parse_ddl(ddl), GOLD, text, None)}


def test_text_support_is_per_sentence_on_word_prefixes() -> None:
    sents = sentences(TEXT)
    assert supported([["comment", "time"]], sents)
    assert not supported([["title", "email"]], sents)
    assert head("Customer_Order_Table") == "order"


def test_gold_passes_against_itself() -> None:
    assert semantic_check(GOLD, GOLD, TEXT, None) == []


def test_other_names_and_a_merged_key_still_pass() -> None:
    assert not checks("""
CREATE TABLE user (email TEXT PRIMARY KEY, name TEXT);
CREATE TABLE post (post_id INT PRIMARY KEY, title TEXT, content TEXT);
CREATE TABLE comment (comment_id INT PRIMARY KEY, email TEXT, post_id INT, content TEXT,
  comment_time TEXT, FOREIGN KEY (email) REFERENCES user(email),
  FOREIGN KEY (post_id) REFERENCES post(post_id));
""")


def test_one_big_table_fails_on_links() -> None:
    got = checks("CREATE TABLE everything (user_id INT, name TEXT, email TEXT, title TEXT, "
                 "content TEXT, comment_time TEXT)")  # fmt: skip
    assert "entity" in got


def test_a_missing_field_and_a_reference_without_key_fail() -> None:
    got = checks("""
CREATE TABLE users (user_id INT PRIMARY KEY, name TEXT);
CREATE TABLE posts (post_id INT PRIMARY KEY, title TEXT, content TEXT);
CREATE TABLE comments (comment_id INT PRIMARY KEY, user_id INT, post_id INT, content TEXT,
  comment_time TEXT, FOREIGN KEY (post_id) REFERENCES posts(post_id));
""")
    assert {"field", "ref", "link"} <= got


def test_a_key_on_the_entity_pair_fails_unless_the_text_states_it() -> None:
    ddl = """
CREATE TABLE users (user_id INT PRIMARY KEY, name TEXT, email TEXT);
CREATE TABLE posts (post_id INT PRIMARY KEY, title TEXT, content TEXT);
CREATE TABLE comments (user_id INT, post_id INT, content TEXT, comment_time TEXT,
  PRIMARY KEY (user_id, post_id), FOREIGN KEY (user_id) REFERENCES users(user_id),
  FOREIGN KEY (post_id) REFERENCES posts(post_id));
"""
    assert "limit" in checks(ddl)
    said = TEXT + " The system keeps one comment for each user on each post."
    assert each_pair(said, "users", "posts")
    assert "limit" not in checks(ddl, said)


def test_a_key_that_names_an_entity_must_point_to_it() -> None:
    got = checks("""
CREATE TABLE users (user_id INT PRIMARY KEY, name TEXT, email TEXT);
CREATE TABLE posts (post_id INT PRIMARY KEY, title TEXT, content TEXT);
CREATE TABLE comments (comment_id INT PRIMARY KEY, user_id INT, post_id INT, content TEXT,
  comment_time TEXT, FOREIGN KEY (user_id) REFERENCES posts(post_id),
  FOREIGN KEY (post_id) REFERENCES posts(post_id));
""")
    assert "target" in got
