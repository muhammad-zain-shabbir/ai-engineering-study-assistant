# Voice AI

## The voice agent pipeline
A voice agent usually works in three stages. Speech-to-text (STT) turns the caller's audio into text. A language model decides what to reply or which tool to use. Text-to-speech (TTS) turns the reply into spoken audio. Some newer systems handle audio directly, but the three-stage design is still common. Every stage adds delay and a chance for errors, so the whole chain must be designed and tested together.

## Latency and streaming
People notice pauses in conversation, so voice systems aim for very short delays. Latency comes from the network, speech recognition, the model, tool calls, and speech synthesis. Common fixes are streaming (starting to speak before the full reply is ready), using faster models, keeping prompts short, running independent steps in parallel, and placing servers near the callers. Measure each stage separately so you know where the time goes.

## Turn-taking and interruptions
Natural conversation needs the agent to know when the caller has finished speaking and when to stop talking if the caller interrupts. This is called turn-taking and barge-in handling. Silence detection that is too fast cuts people off, and detection that is too slow makes the agent feel sluggish. Background noise, accents, and bad phone lines also affect results, so test with real audio, not only clean recordings.

## Telephony and integrations
Voice agents connect to the phone network through telephony providers, using technologies such as SIP trunking or cloud phone APIs. Webhooks notify your system of events, such as a call starting or ending. The agent often needs to connect to calendars, customer databases, and booking systems so it can do useful work, for example checking availability and booking a slot. Each integration needs error handling, because a slow or failing service must not leave the caller in silence.

## Testing voice agents
Test with scripted calls covering normal requests, unclear speech, interruptions, angry callers, and questions outside the agent's scope. Listen to recordings and read transcripts, since a transcript can look fine while the audio sounds awkward. Track measures such as response time, task completion, and how often calls are handed to a human. After every prompt or logic change, re-run the full set to make sure nothing else broke, and release to a small group first.
