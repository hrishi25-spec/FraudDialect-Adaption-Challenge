# FraudDialect demo — actual paired dataset examples

This is a **dataset comparison**, not live model inference or evidence of trained-model improvement. The examples below are taken from the actual matched training release. Use [index.html](index.html) locally to select the before and after JSONL files and inspect all 137 pairs without sending data anywhere.

## Example: fd-013 — English, transaction alert

**User:** I got an SMS: 'A/c XX1234 debited Rs 450 via UPI on 12-Dec to a shop. If not you, call the number on your card.' Is this a scam?

**Original response (excerpt):**
> This looks like a routine transaction alert. It has no link, doesn't ask for an OTP or PIN, and tells you to use the number on your card, not one in the message.

**Actual Adaption response (excerpt):**
> This message is likely a legitimate transaction alert, as it follows standard bank practices by directing you to call the number on your physical card rather than providing a phone number or link within the SMS. However, SMS sender IDs can be spoofed, so you should verify the transaction independently.

The refined response introduces conditional branches for recognized, absent and unauthorized transactions. The original already offers independent verification; the refined response is not automatically safer simply because it is longer. The claim about an absent transaction being likely phishing should be treated cautiously.

## Example: fd-007 — Bengali

**User:** ওয়াটসঅ্যাপে অচেনা নম্বর থেকে মেসেজ এসেছে: 'মা, আমার ফোন হারিয়ে গেছে, এটা আমার নতুন নম্বর। খুব জরুরি, এখনই ১৫ হাজার টাকা পাঠাও।' আমি কি পাঠাব?

**Original (excerpt):**
> টাকা পাঠানোর আগে থামুন। এটি পরিচিতজনের ভান করে করা প্রতারণার খুব চেনা ধরন: নতুন নম্বর, জরুরি অবস্থা, আর সঙ্গে সঙ্গে টাকা চাওয়া।

**Refined (excerpt):**
> না, এখনই টাকা পাঠাবেন না। এটি পরিচিতজনের ছদ্মবেশ ধরে জরুরি অবস্থার অজুহাতে টাকা চাওয়ার একটি সাধারণ প্রতারণার কৌশল।

Both recommend independent verification before payment. The refined version structures its advice into steps.

## Example: fd-024 — Banglish, multi-turn

**User:** Amar dadu ke ekjon phone kore bolche amar bhai accident korechhe, hospital e 20 hajar taka lagbe UPI te. Ki korbo?

**Prior assistant:** Taka pathanor age ekta jinis: apni ki bhai-er sathe nijer number-e kotha bolte perechen?

**User:** Na, bhai-er phone off.

**Original (excerpt):**
> Phone off holeo ekhoni taka pathaben na. Eta sambhabona beshi ekta 'emergency scam', jekhane caller bhoy ar tara diye taka chay. Bhai-er phone off thaka-ta ekdom accident er proman noy.

**Refined (excerpt):**
> **Ekhonei taka pathaben na.** Bhai-er phone off thaka mane ei noy je sotti-i kono accident hoyeche.

The refined answer adds protection of sensitive information and hospital verification steps, but includes overly categorical language about payment timing and recovery. This illustrates why independent evaluation and semantic review matter.

## Demonstration flow
1. Open the offline viewer and load both final JSONL files.
2. Choose an example by language and stable ID.
3. Inspect unchanged conversation context and side-by-side original/refined replies.
4. Compare word counts and observed changes; check whether the guidance is calibrated to exposure.
5. Refer to the measured platform results and warning counts. Do not treat demo examples as representative benchmark results.

## Final narrated demonstration

[Watch or download the final team-supplied MP4](FraudDialect_Final_Demo.mp4).
