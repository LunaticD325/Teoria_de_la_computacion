import pytest
from src.pda import PDATransition, PushdownAutomaton, build_anbn_pda


def test_pda_anbn_anexo1_accepted():
    pda = build_anbn_pda()
    for chain in ["ab", "aabb", "aaabbb", "aaaaabbbbb"]:
        accepted, steps = pda.simulate(chain)
        assert accepted is True
        assert steps[-1].is_final_step is True
        assert steps[-1].accepted is True
        assert steps[-1].state == "q2"
        assert steps[-1].stack == ("X",)


def test_pda_anbn_anexo1_rejected():
    pda = build_anbn_pda()
    for chain in ["", "a", "b", "aab", "abb", "ba", "abab"]:
        accepted, steps = pda.simulate(chain)
        assert accepted is False
        assert steps[-1].accepted is False


def test_pda_step_by_step_trace_aabb():
    pda = build_anbn_pda()
    accepted, steps = pda.simulate("aabb")
    assert accepted is True
    stacks = [s.stack_str for s in steps]
    assert stacks == ["X", "XY", "XYY", "XY", "X", "X"]


def test_pda_empty_stack_acceptance():
    transitions = [
        PDATransition("q0", "q0", "a", "Z", "AZ"),
        PDATransition("q0", "q0", "a", "A", "AA"),
        PDATransition("q0", "q1", "b", "A", "λ"),
        PDATransition("q1", "q1", "b", "A", "λ"),
        PDATransition("q1", "q1", "λ", "Z", "λ"),
    ]
    pda = PushdownAutomaton(
        states={"q0", "q1"},
        input_alphabet={"a", "b"},
        stack_alphabet={"Z", "A"},
        transitions=transitions,
        initial_state="q0",
        initial_stack_symbol="Z",
        final_states=set(),
        acceptance_mode="empty_stack",
    )
    assert pda.simulate("aabb")[0] is True
    assert pda.simulate("aab")[0] is False


def test_pda_nondeterministic_even_palindromes():
    transitions = [
        PDATransition("q0", "q0", "a", "Z", "aZ"),
        PDATransition("q0", "q0", "b", "Z", "bZ"),
        PDATransition("q0", "q0", "a", "a", "aa"),
        PDATransition("q0", "q0", "b", "a", "ba"),
        PDATransition("q0", "q0", "a", "b", "ab"),
        PDATransition("q0", "q0", "b", "b", "bb"),
        PDATransition("q0", "q1", "λ", "Z", "Z"),
        PDATransition("q0", "q1", "λ", "a", "a"),
        PDATransition("q0", "q1", "λ", "b", "b"),
        PDATransition("q1", "q1", "a", "a", "λ"),
        PDATransition("q1", "q1", "b", "b", "λ"),
        PDATransition("q1", "q2", "λ", "Z", "Z"),
    ]
    pda = PushdownAutomaton(
        states={"q0", "q1", "q2"},
        input_alphabet={"a", "b"},
        stack_alphabet={"Z", "a", "b"},
        transitions=transitions,
        initial_state="q0",
        initial_stack_symbol="Z",
        final_states={"q2"},
        acceptance_mode="final_state",
    )
    assert pda.simulate("")[0] is True
    assert pda.simulate("abba")[0] is True
    assert pda.simulate("baab")[0] is True
    assert pda.simulate("abab")[0] is False
    assert pda.simulate("aba")[0] is False


def test_pda_jff_xml_parser():
    jff_xml = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
    <structure>
        <type>pda</type>
        <automaton>
            <state id="0" name="q0"><initial/></state>
            <state id="1" name="q1"/>
            <state id="2" name="q2"><final/></state>
            <transition><from>0</from><to>0</to><read>a</read><pop>Z</pop><push>AZ</push></transition>
            <transition><from>0</from><to>0</to><read>a</read><pop>A</pop><push>AA</push></transition>
            <transition><from>0</from><to>1</to><read>b</read><pop>A</pop><push/></transition>
            <transition><from>1</from><to>1</to><read>b</read><pop>A</pop><push/></transition>
            <transition><from>1</from><to>2</to><read/><pop>Z</pop><push>Z</push></transition>
        </automaton>
    </structure>
    """
    pda = PushdownAutomaton.from_jff_string(jff_xml)
    assert pda.initial_state == "q0"
    assert pda.final_states == {"q2"}
    assert pda.simulate("aaabbb")[0] is True
    assert pda.simulate("aaabb")[0] is False
