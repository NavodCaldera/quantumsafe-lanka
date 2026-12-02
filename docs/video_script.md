# QuantumSafe Lanka: 3-minute demonstration video (Canva)

**Length:** 3:00 · **Format:** Canva *Video* (16:9, 1920 × 1080) · **Audience:** CM3610 lecturer / examiner

Eight short scenes: four use slides from `presentation/QuantumSafe_Lanka_Canva_final_short_v2.pptx` and four use
screen recordings of the app. The voiceover is about 420 words, so read at a brisk, steady pace (about 145 words
per minute). Each scene lists the lecture concepts it shows.

---

## 1. Before you record

1. Start the app (`run_app.bat`), open http://localhost:8501, full screen (F11), browser zoom 90 %.
2. Sidebar: role **IT officer**, strategy **Critical first**, persona **bank**.
3. Record each demo scene as its own short clip (Win + Alt + R, OBS, or Canva's screen recorder).
   Practise the clicks first: every demo clip is only 20 to 35 seconds.
4. Record the voiceover scene by scene, then trim the clips to fit the audio.

---

## 2. Scenes

### Scene 1 · Title (0:00 to 0:12)
- **Visual:** slide 1 (Home), slow zoom-in.
- **On-screen text:** *QuantumSafe Lanka · post-quantum readiness expert system*
- **Voiceover (28 words):**
  > "This is QuantumSafe Lanka, an expert system that tells Sri Lankan organisations whether their encryption
  > will survive quantum computers, and what to do about it."
- **Concepts:** narrow domain, local context.

### Scene 2 · Problem and why an ES (0:12 to 0:38)
- **Visual:** slide 2 (Problem and solution); highlight the Mosca box.
- **On-screen text:** *x + y > z ⇒ exposed*
- **Voiceover (62 words):**
  > "Quantum computers will break RSA, which protects our banks and e-services, and attackers can record
  > traffic today to decrypt it later. Mosca's rule says: if years of secrecy plus years to migrate exceed
  > years until a quantum computer, the data is already exposed. Sri Lanka has very few experts in this,
  > so an expert system makes that expertise available to everyone."
- **Concepts:** why expert systems (scarce expertise, remote access).

### Scene 3 · Architecture and knowledge base (0:38 to 1:00)
- **Visual:** slide 3 (Architecture) for 10 s, then slide 5 (Knowledge base) for 12 s.
- **On-screen text:** *UI · Inference engine · Knowledge base* → *74 MYCIN-style rules from NIST, NSA, CBSL, PDPA*
- **Voiceover (55 words):**
  > "It follows the classic anatomy: a Streamlit interface, the Experta rule engine, and a separate JSON
  > knowledge base, so it works as a shell. The browser is the client and the server does the reasoning.
  > The knowledge base holds 74 MYCIN-style rules, each with a certainty factor, a rationale and a source,
  > acquired MOLE-style and modelled with KADS."
- **Concepts:** UI / IE / KB, ES philosophy and shell, client/server, rules, MOLE, KADS.

### Scene 4 · Inference engine (1:00 to 1:15)
- **Visual:** slide 6 (Inference engine); cards 1 to 6 appear one after another.
- **On-screen text:** *Conflict set → resolution → ask / assume / ignore → backward chaining → forward chaining → propose & revise*
- **Voiceover (38 words):**
  > "The engine forms a conflict set, orders it with one of five conflict-resolution strategies, diagnoses
  > by backward chaining like MYCIN, advises by forward chaining like XCON, and checks its design with
  > propose-and-revise."
- **Concepts:** conflict set and resolution, BC and FC, analysis vs synthesis.

### Scene 5 · Demo: the interview (1:15 to 1:42)
- **Visual (screen clip):**
  1. First question with the **Conflict set** panel visible; open **WHY are you asking this?** (3 s).
  2. Answer **RSA-2048** → **Answer**.
  3. On the next question click **I don't know** → the *assumed* warning appears.
  4. Switch the strategy to **Most common first**; the next question changes.
- **On-screen text:** *The ES asks the questions* · *WHY* · *I don't know → assume, lower CF* · *Conflict resolution*
- **Voiceover (62 words):**
  > "The system leads the interview. It asks this first because rule C1 tops the conflict set, and WHY shows
  > the rule it is pursuing, with its rationale. If I don't know an answer, it assumes the expert's
  > conservative default at lower certainty; I could also skip it. Change the conflict-resolution strategy,
  > and the same knowledge asks a different question next."
- **Concepts:** ES dominates questioning, explainability (WHY), incomplete information, conflict resolution.

### Scene 6 · Demo: results and uncertainty (1:42 to 2:15)
- **Visual (screen clip):** persona **bank** → **Run all**.
  1. Risk banner: **CRITICAL, CF 0.89**, alternatives HIGH and MEDIUM (5 s).
  2. Open **HOW? · HNDL** (6 s).
  3. Mosca chart (5 s).
  4. Open **Second opinion: Bayes' theorem vs MYCIN** (6 s).
- **On-screen text:** *CRITICAL · CF 0.89 · alternatives* · *HOW* · *17 + 4 = 21 > z* · *Bayes 0.90 vs CF 0.90*
- **Voiceover (75 words):**
  > "For this bank the verdict is CRITICAL with certainty 0.89, with HIGH and MEDIUM as alternatives:
  > recommendations, not one exact answer. HOW shows the rules that fired and the MYCIN arithmetic.
  > Mosca: 17 years of secrecy plus 4 to migrate is 21, past every estimate. As a second opinion it also
  > applies Bayes' theorem to the same answers, and both give 0.90. We rely on certainty factors because
  > real probability data doesn't exist yet."
- **Concepts:** level of assurance, alternative solutions, HOW explanation, reasoning under uncertainty
  (MYCIN CF and Bayes).

### Scene 7 · Demo: advice and propose-and-revise (2:15 to 2:42)
- **Visual (screen clip), still the bank:**
  1. Scroll past **Recommended actions** and **Migration strategies** (5 s).
  2. **Propose and revise**: *Verified proposal: PQC gateway*.
  3. Choose *"Stored data and signatures must be protected too"* → **Reject and revise** → *Hybrid transition*;
     open the trace.
- **On-screen text:** *Forward chaining → action plan* · *Propose → Verify → Revise*
- **Voiceover (62 words):**
  > "Forward chaining turns the findings into a prioritised action plan and alternative strategies. Choosing a
  > strategy is a design task, so it uses SALT's propose-and-revise: it proposes a gateway and verifies it
  > against constraints like the Mosca deadline. Like the Design Advisor, I can reject it. I need signatures
  > protected too, so it revises to a hybrid transition and shows every step."
- **Concepts:** forward chaining, recommendations, propose-and-revise (SALT), Design Advisor accept/reject.

### Scene 8 · Shell and close (2:42 to 3:00)
- **Visual (screen clip, 10 s):** role → **Knowledge engineer** → **Knowledge acquisition** tab (rule editor) →
  **Feedback log** tab. Then cut to slide 1 with a *Thank you* card (8 s).
- **On-screen text:** *Add rules without code · validated · feedback refines the KB* → *5 local personas · 54 tests pass*
- **Voiceover (45 words):**
  > "A knowledge engineer adds rules without code, a validator keeps the knowledge consistent, and user
  > feedback refines it. Tested on five Sri Lankan cases, it brings scarce post-quantum expertise to every
  > organisation, and explains every step. Thank you."
- **Concepts:** shell, knowledge acquisition, KB consistency, feedback, validation.

---

## 3. Building it in Canva

1. **Create** a *Video* design (1920 × 1080).
2. **Slides:** open the v2 deck in Canva (or download its pages as PNG) and place slides 1, 2, 3, 5 and 6 as pages.
3. **Upload** the four demo clips and the voiceover files.
4. **Order the pages** by scene and set each page's length to its voiceover (the times above add up to 3:00).
5. **Trim** clips with the scissors tool; cut every loading pause.
6. **Zoom** on small UI text (conflict set, HOW, Bayes table) by cropping the clip or using *Animate → Pan* on
   the screenshots in `docs/screenshots/` (`s7_bayes.png`, `s8_propose.png`, `s9_revised.png`).
7. **Captions:** put the *On-screen text* in a lower-third (navy #1F4E8C box, white text). Turn on auto-captions too.
8. **Highlight** the element being discussed with a navy outline rectangle.
9. **Transitions:** one style only (*Dissolve*, 0.3 s). Background music optional, 5 % volume, muted under demos.
10. **Export:** *Share → Download → MP4, 1080p*. Check that the total is about 3:00.

---

## 4. Lecture concept checklist

| Lecture topic | Scene |
|---|---|
| Why expert systems; local context; narrow domain | 1, 2 |
| Anatomy (UI, IE, KB), ES philosophy, shell, client/server | 3, 8 |
| Rules as knowledge representation; MOLE; KADS | 3 |
| Conflict set and conflict resolution | 4, 5 |
| Backward chaining (MYCIN) and forward chaining (XCON) | 4, 7 |
| Dominates in asking questions | 5 |
| Incomplete information: ask, assume, ignore | 5 |
| Explainability: WHY, HOW | 5, 6 |
| Level of assurance and alternative solutions | 6 |
| Reasoning under uncertainty: MYCIN CF and Bayes | 6 |
| Recommendations rather than exact answers | 6, 7 |
| Analysis vs synthesis; propose-and-revise (SALT); Design Advisor | 4, 7 |
| Knowledge acquisition, KB consistency, feedback | 8 |
