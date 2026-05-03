import React, { useState, useEffect } from 'react';
import Editor from '@monaco-editor/react';
import { FiPlay, FiShare2, FiSave, FiAlertCircle, FiCheckCircle, FiChevronRight, FiCode, FiTerminal, FiGithub } from 'react-icons/fi';
import api from '../services/api';

const OnlineEditor = ({ repos }) => {
    const [code, setCode] = useState('// Write your code here...\nconsole.log("Hello, DeployX!");');
    const [language, setLanguage] = useState('javascript');
    const [output, setOutput] = useState('');
    const [executing, setExecuting] = useState(false);
    const [pushing, setPushing] = useState(false);
    const [statusMsg, setStatusMsg] = useState({ type: '', text: '' });
    
    // Push settings
    const [selectedRepo, setSelectedRepo] = useState('');
    const [filePath, setFilePath] = useState('main.js');
    const [commitMsg, setCommitMsg] = useState('Update via DeployX Online Editor');

    useEffect(() => {
        if (repos && repos.length > 0 && !selectedRepo) {
            setSelectedRepo(repos[0].repoName || repos[0].repo_name);
        }
    }, [repos]);

    const handleRun = async () => {
        setExecuting(true);
        setOutput('Initializing runner...');
        try {
            const res = await api.post('/compile', {
                language,
                code
            });
            
            const jobId = res.data.jobId;
            if (!jobId) throw new Error('No Job ID received');

            // Polling loop
            let attempts = 0;
            const maxAttempts = 15;
            
            while (attempts < maxAttempts) {
                setOutput(`Executing code... (Attempt ${attempts + 1})`);
                const statusRes = await api.get(`/compile/status?id=${jobId}`);
                
                if (statusRes.data.completed) {
                    const result = statusRes.data.run;
                    if (result.stderr) {
                        setOutput(result.stderr);
                    } else {
                        setOutput(result.stdout || 'Code executed successfully (no output).');
                    }
                    setExecuting(false);
                    return;
                }
                
                attempts++;
                await new Promise(resolve => setTimeout(resolve, 800)); // Poll every 800ms
            }
            
            setOutput('Error: Execution timed out on the server.');
        } catch (err) {
            const errorData = err.response?.data;
            setOutput('Error: ' + (errorData?.error || err.message) + (errorData?.details ? `\nDetails: ${errorData.details}` : ''));
        }
        setExecuting(false);
    };

    const handlePush = async () => {
        if (!selectedRepo || !filePath) {
            setStatusMsg({ type: 'error', text: 'Please select a repository and file path' });
            return;
        }

        setPushing(true);
        setStatusMsg({ type: 'info', text: 'Pushing to GitHub...' });
        
        try {
            await api.post('/repos/push', {
                repoFullName: selectedRepo,
                path: filePath,
                content: code,
                message: commitMsg
            });
            setStatusMsg({ type: 'success', text: 'Successfully pushed to GitHub!' });
        } catch (err) {
            setStatusMsg({ type: 'error', text: 'Push failed: ' + (err.response?.data?.error || err.message) });
        }
        setPushing(false);
        setTimeout(() => setStatusMsg({ type: '', text: '' }), 5000);
    };

    const languages = [
        { id: 'javascript', name: 'JavaScript', ext: 'js' },
        { id: 'python', name: 'Python', ext: 'py' },
        { id: 'typescript', name: 'TypeScript', ext: 'ts' },
        { id: 'cpp', name: 'C++', ext: 'cpp' },
        { id: 'java', name: 'Java', ext: 'java' },
        { id: 'go', name: 'Go', ext: 'go' },
    ];

    const onLanguageChange = (langId) => {
        setLanguage(langId);
        const lang = languages.find(l => l.id === langId);
        if (lang) {
            // Update extension in file path if it matches old language
            const oldLang = languages.find(l => filePath.endsWith(l.ext));
            if (oldLang) {
                setFilePath(filePath.replace(`.${oldLang.ext}`, `.${lang.ext}`));
            }
        }
    };

    return (
        <div className="flex flex-col h-[calc(100vh-180px)] gap-4">
            {/* Toolbar */}
            <div className="dashboard-card p-3 flex flex-wrap items-center justify-between gap-4">
                <div className="flex items-center gap-4">
                    <div className="relative group">
                        <select 
                            value={language} 
                            onChange={(e) => onLanguageChange(e.target.value)}
                            className="appearance-none bg-slate-900/50 border border-white/10 text-white text-sm rounded-lg pl-3 pr-8 py-1.5 focus:ring-1 focus:ring-emerald-500/50 outline-none cursor-pointer hover:bg-slate-800/80 transition-all"
                        >
                            {languages.map(l => (
                                <option key={l.id} value={l.id} className="bg-slate-900 text-white">{l.name}</option>
                            ))}
                        </select>
                        <div className="absolute right-2 top-1/2 -translate-y-1/2 pointer-events-none text-slate-500">
                            <FiChevronRight className="rotate-90" size={12} />
                        </div>
                    </div>
                    <button 
                        onClick={handleRun} 
                        disabled={executing}
                        className="flex items-center gap-2 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white text-sm font-bold px-4 py-1.5 rounded-lg transition-all disabled:opacity-50 shadow-lg shadow-emerald-900/20 active:scale-95"
                    >
                        <FiPlay size={14} className={executing ? 'animate-pulse' : ''} />
                        {executing ? 'Running...' : 'Run Code'}
                    </button>
                </div>

                <div className="flex items-center gap-3">
                    <div className="flex items-center gap-2 bg-white/[0.03] border border-white/[0.05] rounded-lg px-3 py-1.5 focus-within:border-indigo-500/50 transition-all">
                        <FiCode size={14} className="text-slate-400" />
                        <div className="relative">
                            <select 
                                value={selectedRepo}
                                onChange={(e) => setSelectedRepo(e.target.value)}
                                className="appearance-none bg-transparent text-white text-xs outline-none pr-5 cursor-pointer max-w-[150px]"
                            >
                                <option value="" className="bg-slate-900">Select Repo</option>
                                {repos.map(r => (
                                    <option key={r._id || r.id} value={r.repoName || r.repo_name} className="bg-slate-900">
                                        {r.repoName || r.repo_name}
                                    </option>
                                ))}
                            </select>
                            <div className="absolute right-0 top-1/2 -translate-y-1/2 pointer-events-none text-slate-500">
                                <FiChevronRight className="rotate-90" size={10} />
                            </div>
                        </div>
                    </div>
                    <input 
                        type="text" 
                        value={filePath} 
                        onChange={(e) => setFilePath(e.target.value)}
                        placeholder="path/to/file.js"
                        className="bg-white/[0.03] border border-white/[0.05] text-white text-xs rounded-lg px-3 py-1.5 w-32 outline-none focus:border-emerald-500/50"
                    />
                    <button 
                        onClick={handlePush}
                        disabled={pushing}
                        className="flex items-center gap-2 bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white text-sm font-bold px-4 py-1.5 rounded-lg transition-all disabled:opacity-50 shadow-lg shadow-indigo-900/20 active:scale-95"
                    >
                        <FiGithub size={16} className="text-emerald-400" />
                        {pushing ? 'Pushing...' : 'Push to GitHub'}
                    </button>
                </div>
            </div>

            {/* Main Area */}
            <div className="flex-1 grid grid-cols-1 lg:grid-cols-3 gap-4 min-h-0">
                {/* Editor */}
                <div className="lg:col-span-2 dashboard-card overflow-hidden flex flex-col">
                    <div className="px-4 py-2 border-b border-white/[0.05] flex items-center justify-between bg-white/[0.01]">
                        <span className="text-[10px] text-slate-500 font-mono uppercase tracking-widest flex items-center gap-2">
                            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500"></div>
                            {filePath || 'untitled'}
                        </span>
                        <div className="flex gap-1.5">
                            <div className="w-2 h-2 rounded-full bg-red-500/20"></div>
                            <div className="w-2 h-2 rounded-full bg-yellow-500/20"></div>
                            <div className="w-2 h-2 rounded-full bg-green-500/20"></div>
                        </div>
                    </div>
                    <div className="flex-1 bg-[#0b0b14]">
                        <Editor
                            height="100%"
                            language={language}
                            theme="vs-dark"
                            value={code}
                            onChange={value => setCode(value)}
                            options={{
                                fontSize: 14,
                                minimap: { enabled: false },
                                scrollBeyondLastLine: false,
                                automaticLayout: true,
                                padding: { top: 16, bottom: 16 },
                                fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
                                renderLineHighlight: 'all',
                                hideCursorInOverviewRuler: true,
                                overviewRulerBorder: false,
                            }}
                        />
                    </div>
                </div>

                {/* Console / Status */}
                <div className="flex flex-col gap-4">
                    <div className="flex-1 dashboard-card flex flex-col overflow-hidden">
                        <div className="px-4 py-2 border-b border-white/[0.05] bg-white/[0.02] flex items-center gap-2">
                            <FiTerminal size={12} className="text-slate-400" />
                            <span className="text-[10px] text-slate-500 font-mono uppercase tracking-widest">Output Console</span>
                        </div>
                        <div className="flex-1 p-4 bg-[#0d0d18] font-mono text-sm overflow-y-auto custom-scrollbar border-t border-white/[0.02]">
                            <pre className="text-slate-300 whitespace-pre-wrap leading-relaxed">{output || '> Ready to run...'}</pre>
                        </div>
                    </div>

                    {/* Status Message */}
                    {statusMsg.text && (
                        <div className={`p-4 rounded-xl border flex items-start gap-3 animate-fadeInUp ${
                            statusMsg.type === 'success' ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400' :
                            statusMsg.type === 'error' ? 'bg-red-500/10 border-red-500/20 text-red-400' :
                            'bg-blue-500/10 border-blue-500/20 text-blue-400'
                        }`}>
                            {statusMsg.type === 'success' ? <FiCheckCircle className="mt-0.5 shrink-0" /> : <FiAlertCircle className="mt-0.5 shrink-0" />}
                            <span className="text-sm font-medium">{statusMsg.text}</span>
                        </div>
                    )}

                    {/* Push Details */}
                    <div className="dashboard-card p-4">
                        <h4 className="text-xs font-bold text-white uppercase tracking-wider mb-3">Push Options</h4>
                        <div className="space-y-3">
                            <div>
                                <label className="text-[10px] text-slate-500 block mb-1 uppercase font-semibold">Commit Message</label>
                                <textarea 
                                    value={commitMsg}
                                    onChange={(e) => setCommitMsg(e.target.value)}
                                    className="w-full bg-white/[0.03] border border-white/[0.05] text-white text-xs rounded-lg p-2 outline-none focus:border-indigo-500/50 h-16 resize-none"
                                />
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default OnlineEditor;
