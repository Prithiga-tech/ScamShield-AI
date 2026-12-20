export default function PrivacyPage() {
  return (
    <div className="arrive max-w-[72ch]">
      <h1 className="m-0 text-4xl">Privacy and limits</h1>
      <h2 className="mt-8 mb-2 text-xl">Privacy notice</h2>
      <ul className="space-y-2 pl-5 text-mist/90">
        <li>Messages, links and screenshots are analysed by the backend running on this computer.</li>
        <li>Nothing is sent to an outside service unless you configure an external reputation key in <code>backend/.env</code>. That check sends only the URL, and the dashboard says whether it is on.</li>
        <li>History stores the score, findings and a short excerpt (up to 160 characters) in a local SQLite file. Full message text and uploaded images are never saved. Excerpts can be turned off with <code>STORE_INPUT_EXCERPT=false</code>.</li>
        <li>API keys live only in backend environment variables, never in the browser code.</li>
      </ul>
      <h2 className="mt-8 mb-2 text-xl">How to read a score</h2>
      <ul className="space-y-2 pl-5 text-mist/90">
        <li>The 0–100 value is a <strong>heuristic risk score</strong> that blends transparent rules (60%) with a machine-learning model (40%). It is not a calibrated probability.</li>
        <li>A low score does not prove a message or link is safe. A high score does not prove fraud.</li>
        <li>Links are never opened. Without an external reputation check, the verdict on a link rests on its text alone.</li>
        <li>The starter model was trained on a small synthetic dataset, so its evaluation figures are rough and likely optimistic. Short, ambiguous or Tamil-script messages may be scored inconsistently.</li>
      </ul>
      <h2 className="mt-8 mb-2 text-xl">Disclaimer</h2>
      <p className="text-mist/90">ScamShield AI is decision support, not a substitute for expert investigation. If money or credentials are at risk, contact your bank through its official number and report at cybercrime.gov.in or 1930 (India).</p>
    </div>
  );
}
