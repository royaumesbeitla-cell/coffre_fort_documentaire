import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { FileText, Upload, Search, LogOut, Shield, File, Loader2 } from 'lucide-react';

const API_URL = 'http://localhost:8000'; // Adjust if needed

function App() {
    const [token, setToken] = useState(localStorage.getItem('token'));
    const [user, setUser] = useState(null);
    const [documents, setDocuments] = useState([]);
    const [loading, setLoading] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [searchQuery, setSearchQuery] = useState('');

    // Login State
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');

    useEffect(() => {
        if (token) {
            fetchDocuments();
            // Decode token for user info (simplified)
            try {
                const payload = JSON.parse(atob(token.split('.')[1]));
                setUser({ username: payload.sub, role: payload.role });
            } catch (e) {
                logout();
            }
        }
    }, [token]);

    const login = async (e) => {
        e.preventDefault();
        try {
            const formData = new FormData();
            formData.append('username', username);
            formData.append('password', password);
            const res = await axios.post(`${API_URL}/token`, formData);
            const newToken = res.data.access_token;
            localStorage.setItem('token', newToken);
            setToken(newToken);
        } catch (err) {
            alert('Login failed');
        }
    };

    const logout = () => {
        localStorage.removeItem('token');
        setToken(null);
        setUser(null);
        setDocuments([]);
    };

    const fetchDocuments = async () => {
        setLoading(true);
        try {
            const res = await axios.get(`${API_URL}/documents`, {
                headers: { Authorization: `Bearer ${token}` }
            });
            // Mayan returns { count: ..., results: [...] }
            setDocuments(res.data.results || []);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const handleUpload = async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        setUploading(true);
        const formData = new FormData();
        formData.append('file', file);

        try {
            const res = await axios.post(`${API_URL}/documents/upload`, formData, {
                headers: {
                    Authorization: `Bearer ${token}`,
                    'Content-Type': 'multipart/form-data'
                }
            });
            alert('Document uploaded successfully! AI Analysis: ' + JSON.stringify(res.data.ai_analysis));
            fetchDocuments();
        } catch (err) {
            alert('Upload failed');
            console.error(err);
        } finally {
            setUploading(false);
        }
    };

    if (!token) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-slate-900 p-4">
                <div className="glass-panel p-8 w-full max-w-md">
                    <div className="flex justify-center mb-6">
                        <Shield className="w-12 h-12 text-indigo-500" />
                    </div>
                    <h1 className="text-2xl font-bold text-center mb-6 bg-gradient-to-r from-indigo-400 to-cyan-400 bg-clip-text text-transparent">
                        Coffre-Fort Documentaire
                    </h1>
                    <form onSubmit={login} className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-slate-400 mb-1">Username</label>
                            <input
                                type="text"
                                className="input-field"
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                                placeholder="admin"
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-slate-400 mb-1">Password</label>
                            <input
                                type="password"
                                className="input-field"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                placeholder="admin"
                            />
                        </div>
                        <button type="submit" className="btn-primary w-full">
                            Sign In
                        </button>
                    </form>
                    <div className="mt-4 text-center text-xs text-slate-500">
                        Default: admin / admin
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-slate-900 text-slate-100">
            {/* Navbar */}
            <nav className="border-b border-slate-800 bg-slate-900/50 backdrop-blur sticky top-0 z-10">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex items-center justify-between h-16">
                        <div className="flex items-center gap-2">
                            <Shield className="w-8 h-8 text-indigo-500" />
                            <span className="font-bold text-lg hidden sm:block">Coffre-Fort</span>
                        </div>
                        <div className="flex items-center gap-4">
                            <div className="text-sm text-slate-400">
                                {user?.username} <span className="text-xs bg-slate-800 px-2 py-0.5 rounded text-indigo-400 uppercase">{user?.role}</span>
                            </div>
                            <button onClick={logout} className="p-2 hover:bg-slate-800 rounded-full transition-colors">
                                <LogOut className="w-5 h-5 text-slate-400" />
                            </button>
                        </div>
                    </div>
                </div>
            </nav>

            {/* Main Content */}
            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">

                {/* Actions Bar */}
                <div className="flex flex-col sm:flex-row gap-4 justify-between items-center mb-8">
                    <div className="relative w-full sm:w-96">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" />
                        <input
                            type="text"
                            placeholder="Search documents..."
                            className="input-field pl-10"
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                        />
                    </div>

                    <label className={`btn-primary cursor-pointer flex items-center gap-2 ${uploading ? 'opacity-50 cursor-not-allowed' : ''}`}>
                        {uploading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Upload className="w-5 h-5" />}
                        <span>Upload Document</span>
                        <input type="file" className="hidden" onChange={handleUpload} disabled={uploading} />
                    </label>
                </div>

                {/* Documents Grid */}
                {loading ? (
                    <div className="flex justify-center py-20">
                        <Loader2 className="w-10 h-10 text-indigo-500 animate-spin" />
                    </div>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {documents.filter(d => d.label.toLowerCase().includes(searchQuery.toLowerCase())).map((doc) => (
                            <div key={doc.id} className="glass-panel p-6 hover:border-indigo-500/50 transition-colors group">
                                <div className="flex items-start justify-between mb-4">
                                    <div className="p-3 bg-indigo-500/10 rounded-lg group-hover:bg-indigo-500/20 transition-colors">
                                        <FileText className="w-8 h-8 text-indigo-400" />
                                    </div>
                                    <span className="text-xs text-slate-500 font-mono">ID: {doc.id}</span>
                                </div>
                                <h3 className="font-semibold text-lg mb-2 truncate" title={doc.label}>{doc.label}</h3>
                                <p className="text-sm text-slate-400 mb-4 line-clamp-2">
                                    {doc.description || "No description available."}
                                </p>
                                <div className="flex items-center justify-between text-xs text-slate-500 border-t border-slate-700/50 pt-4">
                                    <span>{new Date(doc.datetime_created).toLocaleDateString()}</span>
                                    <span className="bg-slate-800 px-2 py-1 rounded">PDF</span>
                                </div>
                            </div>
                        ))}

                        {!loading && documents.length === 0 && (
                            <div className="col-span-full text-center py-20 text-slate-500">
                                <File className="w-16 h-16 mx-auto mb-4 opacity-20" />
                                <p>No documents found. Upload one to get started.</p>
                            </div>
                        )}
                    </div>
                )}
            </main>
        </div>
    );
}

export default App;
