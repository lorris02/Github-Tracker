import { useEffect, useState } from "react";
import Signup from "./pages/Signup";

function App() {
  const [status, setStatus] = useState("checking...");

  useEffect(() => {
    fetch("http://localhost:8000/health")
      .then((res) => res.json())
      .then((data) => setStatus(data.status))
      .catch(() => setStatus("backend not reachable"));
  }, []);

  return (
    <main>
      <h1>GitHub Tracker</h1>
      <p>Backend status: {status}</p>
      <Signup />
    </main>
  );
}

export default App;