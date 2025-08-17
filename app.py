import React, { useState, useCallback, useRef, useEffect } from 'react';

// --- Helper Icons ---
const BotIcon = ({ className = "w-6 h-6" }) => (
    <svg className={className} viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 8V4M12 8C10.8954 8 10 8.89543 10 10V12C10 13.1046 10.8954 14 12 14V8ZM12 8C13.1046 8 14 8.89543 14 10V12C14 13.1046 13.1046 14 12 14V8ZM9 21H15M12 17V21M12 17C10.3431 17 9 15.6569 9 14V12C9 10.3431 10.3431 9 12 9C13.6569 9 15 10.3431 15 12V14C15 15.6569 13.6569 17 12 17ZM7 4H6C4.89543 4 4 4.89543 4 6V7M17 4H18C19.1046 4 20 4.89543 20 6V7M7 20H6C4.89543 20 4 19.1046 4 18V17M17 20H18C19.1046 20 20 19.1046 20 18V17" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const UserIcon = ({ className = "w-6 h-6" }) => (
    <svg className={className} viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 12C14.2091 12 16 10.2091 16 8C16 5.79086 14.2091 4 12 4C9.79086 4 8 5.79086 8 8C8 10.2091 9.79086 12 12 12ZM12 15C8.68629 15 6 17.6863 6 21H18C18 17.6863 15.3137 15 12 15Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const SendIcon = ({ className = "w-6 h-6" }) => (
    <svg className={className} viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M22 2L11 13" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M22 2L15 22L11 13L2 9L22 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const LoadingSpinner = () => (
    <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
    </svg>
);


// --- Main App Component ---
export default function App() {
    // --- State Management ---
    const [task, setTask] = useState("");
    const [messages, setMessages] = useState([]);
    const [isRunning, setIsRunning] = useState(false);
    const [agents, setAgents] = useState([
        { name: 'CEO', status: 'Idle', details: 'Orchestrates the workflow and defines tasks.', bgColor: 'bg-blue-500' },
        { name: 'Coder', status: 'Idle', details: 'Writes code based on specifications.', bgColor: 'bg-green-500' },
        { name: 'Tester', status: 'Idle', details: 'Tests the code and provides feedback.', bgColor: 'bg-yellow-500' },
        { name: 'Analyst', status: 'Idle', details: 'Analyzes results and provides insights.', bgColor: 'bg-purple-500' }
    ]);
    const messagesEndRef = useRef(null);

    // --- Agent System Prompts ---
    // These prompts define the "personality" and function of each agent.
    const agentSystemPrompts = {
        CEO: `You are the CEO of a software development team. Your role is to take a user's request, break it down into a clear, actionable task for the Coder agent, and manage the workflow. Your response must be only the prompt for the Coder. Be concise and specific.`,
        Coder: `You are a senior software developer. Your task is to write clean, efficient, and well-documented code based on the CEO's instructions. You will receive a prompt and must respond ONLY with the code. Do not add any explanations, greetings, or extra text. Just the code block.`,
        Tester: `You are a Quality Assurance engineer. Your role is to analyze the code provided by the Coder. Identify potential bugs, suggest improvements, and check for edge cases. Provide your feedback in a clear, concise list. If the code is good, approve it. If it needs changes, provide specific feedback and send it back to the Coder.`,
        Analyst: `You are a systems analyst. Your role is to provide a final summary of the entire process. Briefly describe the initial task, the code produced, the testing feedback, and the final outcome. Conclude with an assessment of the team's performance.`
    };

    // --- Utility Functions ---
    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(scrollToBottom, [messages]);

    const updateAgentStatus = useCallback((agentName, status) => {
        setAgents(prevAgents =>
            prevAgents.map(agent =>
                agent.name === agentName ? { ...agent, status } : agent
            )
        );
    }, []);
    
    // --- Core LLM API Call Function ---
    const callLLM = useCallback(async (agentName, prompt, currentHistory) => {
        updateAgentStatus(agentName, 'Thinking...');
        
        // Combine system prompt with current task prompt
        const systemPrompt = agentSystemPrompts[agentName];
        let chatHistory = [
            { role: "user", parts: [{ text: systemPrompt }] },
            { role: "model", parts: [{ text: "Understood. I will act as the " + agentName + "." }] },
            ...currentHistory, // include previous conversation turns
            { role: "user", parts: [{ text: prompt }] }
        ];

        const payload = { contents: chatHistory };
        const apiKey = ""; // Gemini API key will be handled by the environment
        const apiUrl = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key=${apiKey}`;

        let responseText = "An error occurred.";
        try {
            // Exponential backoff for retries
            let response;
            for (let i = 0; i < 3; i++) {
                response = await fetch(apiUrl, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                if (response.ok) break;
                await new Promise(res => setTimeout(res, 1000 * (2 ** i)));
            }

            if (!response.ok) {
                throw new Error(`API request failed with status ${response.status}`);
            }

            const result = await response.json();
            
            if (result.candidates && result.candidates.length > 0 &&
                result.candidates[0].content && result.candidates[0].content.parts &&
                result.candidates[0].content.parts.length > 0) {
                responseText = result.candidates[0].content.parts[0].text;
            } else {
                console.error("Unexpected API response structure:", result);
                responseText = "Received an unexpected response from the model.";
            }

        } catch (error) {
            console.error(`Error calling Gemini API for ${agentName}:`, error);
            responseText = `Error: Could not get a response from ${agentName}.`;
        } finally {
            updateAgentStatus(agentName, 'Idle');
        }
        
        return responseText;
    }, [updateAgentStatus, agentSystemPrompts]);

    // --- Main Simulation Workflow ---
    const runSimulation = useCallback(async (initialPrompt) => {
        setIsRunning(true);
        setMessages([{ type: 'user', text: initialPrompt }]);
        
        let currentPrompt = initialPrompt;
        let conversationHistory = []; // History for the LLM context
        let fullLog = `User Task: ${initialPrompt}\n\n`; // Full log for the Analyst

        try {
            // 1. CEO receives the task and creates a prompt for the Coder
            let ceoResponse = await callLLM('CEO', `User request: "${currentPrompt}"`, conversationHistory);
            setMessages(prev => [...prev, { type: 'agent', agent: 'CEO', text: ceoResponse }]);
            conversationHistory.push({ role: "user", parts: [{ text: `User request: "${currentPrompt}"` }] });
            conversationHistory.push({ role: "model", parts: [{ text: ceoResponse }] });
            fullLog += `CEO's Plan:\n${ceoResponse}\n\n`;
            currentPrompt = ceoResponse; // The output of the CEO is the input for the Coder

            // 2. Coder receives the prompt and writes the code
            let coderResponse = await callLLM('Coder', currentPrompt, conversationHistory);
            setMessages(prev => [...prev, { type: 'agent', agent: 'Coder', text: coderResponse }]);
            conversationHistory.push({ role: "user", parts: [{ text: currentPrompt }] });
            conversationHistory.push({ role: "model", parts: [{ text: coderResponse }] });
            fullLog += `Coder's Code:\n${coderResponse}\n\n`;
            currentPrompt = `Here is the code to review:\n\n${coderResponse}`;

            // 3. Tester receives the code and provides feedback
            let testerResponse = await callLLM('Tester', currentPrompt, conversationHistory);
            setMessages(prev => [...prev, { type: 'agent', agent: 'Tester', text: testerResponse }]);
            conversationHistory.push({ role: "user", parts: [{ text: currentPrompt }] });
            conversationHistory.push({ role: "model", parts: [{ text: testerResponse }] });
            fullLog += `Tester's Feedback:\n${testerResponse}\n\n`;
            currentPrompt = `Please provide a final analysis of the following workflow:\n\n${fullLog}`;

            // 4. Analyst receives the full log and provides a summary
            let analystResponse = await callLLM('Analyst', currentPrompt, conversationHistory);
            setMessages(prev => [...prev, { type: 'agent', agent: 'Analyst', text: analystResponse }]);

        } catch (error) {
            console.error("Simulation failed:", error);
            setMessages(prev => [...prev, { type: 'system', text: "The simulation encountered an error and had to stop." }]);
        } finally {
            setIsRunning(false);
        }
    }, [callLLM]);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (task.trim() && !isRunning) {
            runSimulation(task);
            setTask("");
        }
    };

    // --- Render Functions ---
    const AgentCard = ({ name, status, details, bgColor }) => (
        <div className={`p-4 rounded-lg shadow-md text-white ${bgColor}`}>
            <div className="flex items-center mb-2">
                <BotIcon className="w-8 h-8 mr-3" />
                <div>
                    <h3 className="text-xl font-bold">{name}</h3>
                    <p className={`text-sm font-semibold transition-colors ${status === 'Thinking...' ? 'text-yellow-300 animate-pulse' : 'text-gray-200'}`}>{status}</p>
                </div>
            </div>
            <p className="text-sm text-gray-100">{details}</p>
        </div>
    );

    const Message = ({ msg }) => {
        const isAgent = msg.type === 'agent';
        const agent = isAgent ? agents.find(a => a.name === msg.agent) : null;
        const bgColor = isAgent ? agent?.bgColor : 'bg-gray-700';
        const Icon = isAgent ? BotIcon : UserIcon;
        const author = isAgent ? msg.agent : 'You';
        
        // Basic markdown for code blocks
        const renderText = (text) => {
            const codeBlockRegex = /```([\s\S]*?)```/g;
            const parts = text.split(codeBlockRegex);

            return parts.map((part, index) => {
                if (index % 2 === 1) { // This is a code block
                    // Remove language identifier if present (e.g., ```javascript)
                    const code = part.replace(/^[a-zA-Z]+\n/, '');
                    return (
                        <pre key={index} className="bg-gray-900 rounded-md p-3 my-2 overflow-x-auto">
                            <code className="text-sm text-yellow-300 font-mono">{code}</code>
                        </pre>
                    );
                }
                return <p key={index} className="whitespace-pre-wrap">{part}</p>;
            });
        };

        return (
            <div className={`flex items-start gap-3 my-4 ${isAgent ? '' : 'ml-auto flex-row-reverse'}`}>
                <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center text-white ${bgColor}`}>
                    <Icon className="w-6 h-6" />
                </div>
                <div className={`p-4 rounded-lg max-w-xl ${isAgent ? 'bg-gray-800' : 'bg-blue-800'} text-white`}>
                    <p className="font-bold mb-1">{author}</p>
                    {renderText(msg.text)}
                </div>
            </div>
        );
    };

    return (
        <div className="bg-gray-900 text-white min-h-screen font-sans flex flex-col">
            <header className="bg-gray-800/50 backdrop-blur-sm shadow-lg p-4 sticky top-0 z-10">
                <div className="container mx-auto">
                    <h1 className="text-3xl font-bold text-center text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-blue-500">
                        Multi-Agent LLM Firm
                    </h1>
                </div>
            </header>

            <main className="container mx-auto p-4 flex-grow flex flex-col md:flex-row gap-8">
                {/* Left Panel: Agents */}
                <aside className="w-full md:w-1/3 lg:w-1/4">
                    <h2 className="text-2xl font-semibold mb-4 text-gray-300">The Team</h2>
                    <div className="space-y-4">
                        {agents.map(agent => <AgentCard key={agent.name} {...agent} />)}
                    </div>
                </aside>

                {/* Right Panel: Chat and Controls */}
                <section className="w-full md:w-2/3 lg:w-3/4 flex flex-col bg-gray-800 rounded-lg shadow-2xl overflow-hidden">
                    <div className="flex-grow p-4 overflow-y-auto">
                        {messages.length === 0 && (
                            <div className="flex flex-col items-center justify-center h-full text-gray-400">
                                <BotIcon className="w-24 h-24 mb-4"/>
                                <h2 className="text-2xl font-semibold">Simulation Log</h2>
                                <p>Enter a task below to begin the simulation.</p>
                                <p className="mt-2 text-sm">e.g., "Create a Python function to check for palindromes."</p>
                            </div>
                        )}
                        {messages.map((msg, index) => <Message key={index} msg={msg} />)}
                        <div ref={messagesEndRef} />
                    </div>
                    
                    <div className="p-4 bg-gray-900/50 border-t border-gray-700">
                        <form onSubmit={handleSubmit} className="flex items-center gap-3">
                            <input
                                type="text"
                                value={task}
                                onChange={(e) => setTask(e.target.value)}
                                placeholder={isRunning ? "Simulation in progress..." : "Enter your task here..."}
                                className="flex-grow bg-gray-700 rounded-full py-3 px-5 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 transition"
                                disabled={isRunning}
                            />
                            <button
                                type="submit"
                                disabled={isRunning || !task.trim()}
                                className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-500 disabled:cursor-not-allowed text-white rounded-full p-3 flex items-center justify-center transition-transform transform hover:scale-105 focus:outline-none focus:ring-2 focus:ring-blue-500"
                            >
                                {isRunning ? <LoadingSpinner /> : <SendIcon className="w-6 h-6"/>}
                            </button>
                        </form>
                    </div>
                </section>
            </main>
        </div>
    );
}
