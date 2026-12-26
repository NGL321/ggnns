"""What the page offers to hide."""

# name, and what it does in a few words
STRAIGHT = {
    "mixer(A, relay(-A))": "answers to change",
    "mixer(A, mixer(B, -↩1st mixer))": "keeps a rhythm",
    "mixer(A, -keeper(↩mixer))": "corrects too late",
    "relay(relay(mixer(A, ↩1st relay)))": "a ring of three",
    "mixer(keeper(A), -relay(the same keeper))": "adds up, and undoes it",
}
ON_OFF = {
    "switch(A, switch(B, ↩1st switch))": "who came first?",
    "switch(A, relay(↩switch))": "ticks while A is on",
    "switch(A, relay(A))": "answers when A comes on",
}
# more on/off parts, to share the neurons with
OTHERS = (
    "relay(switch(A, B))",
    "switch(relay(B), A)",
    "switch(A, relay(B))",
    "switch(A, relay(switch(B, A)))",
    "relay(switch(B, relay(A)))",
    "relay(switch(A, switch(B, ↩relay)))",
    "switch(A, relay(switch(B, ↩1st switch)))",
)
