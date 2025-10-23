/**
 * Example React Web UI for VA Agent
 *
 * This demonstrates how to build a web interface that users can access
 * instead of running Python scripts.
 */

"use client";

import { useStream } from "@langchain/langgraph-sdk/react";
import { LoadExternalComponent } from "@langchain/langgraph-sdk/react-ui";
import { useState } from "react";

export default function VAAgentUI() {
  const [input, setInput] = useState("");

  // Connect to deployed LangGraph API
  const { thread, submit, values } = useStream({
    apiUrl: "http://localhost:2024",  // Your LangGraph server
    assistantId: "va-agent",
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    submit({
      messages: [{ role: "user", content: input }],
    });
    setInput("");
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">
        Verbal Autopsy Analysis Agent
      </h1>

      {/* Chat Messages */}
      <div className="bg-gray-100 rounded-lg p-4 h-96 overflow-y-auto mb-4">
        {thread.messages.map((message) => (
          <div
            key={message.id}
            className={`mb-4 ${
              message.type === "human" ? "text-right" : "text-left"
            }`}
          >
            <div
              className={`inline-block p-3 rounded-lg ${
                message.type === "human"
                  ? "bg-blue-500 text-white"
                  : "bg-white text-gray-800"
              }`}
            >
              {message.content}

              {/* Render any UI components sent by the agent */}
              {values.ui
                ?.filter((ui) => ui.metadata?.message_id === message.id)
                .map((ui) => (
                  <LoadExternalComponent
                    key={ui.id}
                    stream={thread}
                    message={ui}
                  />
                ))}
            </div>
          </div>
        ))}
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about WHO verbal autopsy data..."
          className="flex-1 p-3 border border-gray-300 rounded-lg"
        />
        <button
          type="submit"
          className="px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
        >
          Send
        </button>
      </form>

      {/* Quick Action Buttons */}
      <div className="mt-4 flex gap-2">
        <button
          onClick={() =>
            submit({
              messages: [
                { role: "user", content: "What's in the WHO dataset?" },
              ],
            })
          }
          className="px-4 py-2 bg-gray-200 rounded hover:bg-gray-300"
        >
          Dataset Info
        </button>
        <button
          onClick={() =>
            submit({
              messages: [
                { role: "user", content: "Analyze 50 records" },
              ],
            })
          }
          className="px-4 py-2 bg-gray-200 rounded hover:bg-gray-300"
        >
          Analyze Records
        </button>
        <button
          onClick={() =>
            submit({
              messages: [
                { role: "user", content: "Data quality report for 100 records" },
              ],
            })
          }
          className="px-4 py-2 bg-gray-200 rounded hover:bg-gray-300"
        >
          Quality Report
        </button>
      </div>
    </div>
  );
}
