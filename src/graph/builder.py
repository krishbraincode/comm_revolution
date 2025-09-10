# src/graph/builder.py
from langgraph.graph import StateGraph, END
from src.graph.state import ConversationState
from src.services import speech_to_text, translator, text_to_speech

def pilot_node(state: ConversationState):
    """Node representing the pilot's turn to speak."""
    print("---PILOT'S TURN---")
    # In a real app, this would get live audio. Here we simulate it from the state.
    input_audio_bytes = state['messages'][-1]
    
    transcribed_text = speech_to_text.transcribe_audio(input_audio_bytes, language_code=state['pilot_language'])
    print(f"Pilot said (transcribed): {transcribed_text}")
    
    translated_text = translator.translate_text(transcribed_text)
    print(f"Translated for ATC: {translated_text}")
    
    output_audio_bytes = text_to_speech.convert_text_to_speech(translated_text)
    
    return {"messages": [output_audio_bytes]}

def atc_node(state: ConversationState):
    """Node representing the ATC's turn to speak."""
    print("---ATC'S TURN---")
    input_audio_bytes = state['messages'][-1]
    
    transcribed_text = speech_to_text.transcribe_audio(input_audio_bytes, language_code=state['atc_language'])
    print(f"ATC said (transcribed): {transcribed_text}")
    
    translated_text = translator.translate_text(transcribed_text)
    print(f"Translated for Pilot: {translated_text}")

    output_audio_bytes = text_to_speech.convert_text_to_speech(translated_text)

    return {"messages": [output_audio_bytes]}

def should_continue(state: ConversationState):
    """Determine whether to continue the conversation."""
    # For this example, we'll stop after 4 turns.
    if len(state['messages']) > 4:
        return "end"
    # A real implementation would check for a "goodbye" message or other terminators.
    last_message_from_pilot = state['messages'][-2] # Crude check based on turn order
    if "pilot" in str(last_message_from_pilot):
        return "to_atc"
    else:
        return "to_pilot"
        
def build_graph():
    workflow = StateGraph(ConversationState)
    workflow.add_node("pilot", pilot_node)
    workflow.add_node("atc", atc_node)

    workflow.set_entry_point("pilot")
    
    workflow.add_conditional_edges(
        "pilot",
        lambda x: "to_atc",
        {"to_atc": "atc"}
    )
    workflow.add_conditional_edges(
        "atc",
        lambda x: "to_pilot",
        {"to_pilot": "pilot"}
    )
    # This logic needs refinement for a real back-and-forth conversation.
    # For simplicity, we'll create a more direct graph for the API.
    
    app = workflow.compile()
    return app

# Simplified graph for single-turn API call
def create_translation_graph():
    workflow = StateGraph(ConversationState)

    def translate_and_respond(state: ConversationState):
        """A single node to perform one-way translation."""
        audio_bytes = state['messages'][-1]
        source_lang = state['pilot_language'] # Assuming pilot is always the source for this simple graph
        target_lang = state['atc_language']

        transcribed = speech_to_text.transcribe_audio(audio_bytes, language_code=source_lang)
        if not transcribed: return {"messages": [b""]}
        
        translated = translator.translate_text(transcribed)
        if not translated: return {"messages": [b""]}

        output_audio = text_to_speech.convert_text_to_speech(translated)
        return {"messages": [output_audio]}

    workflow.add_node("translate", translate_and_respond)
    workflow.add_edge("translate", END)
    workflow.set_entry_point("translate")

    return workflow.compile()