"""Step 2 tests. Run: python test_step2.py"""

from tools import (search_clue, decode_message, check_alibi,
                   travel_time, add_minutes)

print(search_clue("footprints"))
print(search_clue("secret note"))      # 2 words -> fallback
print(search_clue("CCTV"))
print(search_clue("unicorn"))
print(decode_message("FUXPEV OHDG WR D TXLHW SODFH", 3))
print(check_alibi("Chef Tensor"))
print(check_alibi("prof pixel"))          # lowercase + no dot
print(check_alibi("Batman"))              # bad input -> helpful message
print(travel_time("Library"))
print(travel_time("Moon"))
print(add_minutes("13:10", 8))
print(add_minutes("23:50", 20))           # midnight wrap
print(add_minutes("1pm", 5))              # bad format

assert decode_message("FUXPEV OHDG WR D TXLHW SODFH", 3) == "CRUMBS LEAD TO A QUIET PLACE"
assert check_alibi("pixel")["place"] == "Lecture Hall B"
assert search_clue("secret note")["matches"][0]["id"] == "C3"
assert travel_time("library")["minutes_to_scene"] == 8
assert "valid_suspects" in check_alibi("Batman")
assert add_minutes("13:10", 8) == "13:18" and add_minutes("23:50", 20) == "00:10"
print("ALL PASS")