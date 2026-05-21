"""
╔══════════════════════════════════════════════════════════════════╗
║   TASK 1 — TURING MACHINE ENGINE                                ║
║   Owner: Member 1                                                ║
║                                                                  ║
║   Responsibilities                                               ║
║   ─────────────────                                              ║
║   • Implement the formal definition  M = (Q, Σ, Γ, δ, q0, F)    ║
║   • Step-by-step execution generator                             ║
║   • Halt / accept / reject / timeout handling                    ║
║   • This module has NO GUI dependency — pure logic only.         ║
║                                                                  ║
║   Reference: CSCI419 Lecture 9 (slides 10, 27, 29, 50)          ║
╚══════════════════════════════════════════════════════════════════╝
"""


class TuringMachine:
    """
    A deterministic single-tape Turing Machine.

    Formal definition (slide 10 of the lecture):
        M = (Q, Σ, Γ, δ, q0, ◊, F)
    where
        Q                 = set of states
        Σ (alphabet)      = input alphabet
        Γ (tape_alphabet) = tape alphabet (Σ ⊊ Γ, includes blank)
        δ (transitions)   = transition function: (state, symbol) → (state, symbol, dir)
        q0 (start_state)  = initial state
        ◊ (BLANK)         = blank symbol
        F (accept_states) = set of accepting states
        reject_states     = optional set of rejecting states
    """

    BLANK = '_'   # The blank symbol on the tape

    def __init__(self, states, alphabet, tape_alphabet, transitions,
                 start_state, accept_states, reject_states):
        self.states        = states
        self.alphabet      = alphabet
        self.tape_alphabet = tape_alphabet
        self.transitions   = transitions          # {(state, sym): (new_state, write, 'L'/'R')}
        self.start_state   = start_state
        self.accept_states = set(accept_states)
        self.reject_states = set(reject_states)

    # ──────────────────────────────────────────────────────────────
    #  run(input_string)  →  generator of (tape, head, state, status, msg)
    # ──────────────────────────────────────────────────────────────
    def run(self, input_string, max_steps=5000):
        """
        Execute the machine on an input string and yield the
        configuration after each step.

        Each yielded tuple has:
            tape   : list of tape symbols
            head   : current head position (index)
            state  : current state name
            status : 'running' | 'accepted' | 'rejected'
            msg    : human-readable description of this step
        """
        # ── Initialise the tape ────────────────────────────────
        tape  = list(input_string) if input_string else [self.BLANK]
        tape += [self.BLANK] * 60          # pad with blanks for visualisation
        head  = 0
        state = self.start_state

        # Initial configuration
        yield (tape[:], head, state, 'running',
               f'INIT   input = {input_string!r}   state = {state}   head @ {head}')

        # ── Execute up to max_steps transitions ─────────────────
        for step in range(1, max_steps + 1):

            # Extend tape on the left if head went off the edge
            if head < 0:
                tape.insert(0, self.BLANK)
                head = 0
            # Extend tape on the right
            while head >= len(tape):
                tape.append(self.BLANK)

            sym = tape[head]
            key = (state, sym)

            # ─── No transition defined → machine HALTS (slide 27)
            if key not in self.transitions:
                status = 'accepted' if state in self.accept_states else 'rejected'
                yield (tape[:], head, state, status,
                       f'HALT   no δ({state}, {sym!r})   →   {status.upper()}')
                return

            # ─── Apply δ : write, change state, move head
            new_state, write, direction = self.transitions[key]
            old_state  = state
            tape[head] = write
            state      = new_state
            head      += (1 if direction == 'R' else -1)

            # Re-handle left-edge after the move
            if head < 0:
                tape.insert(0, self.BLANK)
                head = 0

            # ─── Did we just enter an accept / reject state?
            if state in self.accept_states:
                yield (tape[:], head, state, 'accepted',
                       f'STEP {step:>4}   δ({old_state}, {sym!r}) → ({new_state}, {write!r}, {direction})   →   ACCEPTED ✓')
                return

            if state in self.reject_states:
                yield (tape[:], head, state, 'rejected',
                       f'STEP {step:>4}   δ({old_state}, {sym!r}) → ({new_state}, {write!r}, {direction})   →   REJECTED ✗')
                return

            # ─── Normal step
            yield (tape[:], head, state, 'running',
                   f'STEP {step:>4}   δ({old_state}, {sym!r}) → ({new_state}, {write!r}, {direction})   head @ {head}')

        # ── Exceeded max_steps  ⇒  treat as infinite-loop / reject
        yield (tape[:], head, state, 'rejected',
               f'TIMEOUT  — exceeded {max_steps} steps (possible infinite loop)   →   REJECTED ✗')