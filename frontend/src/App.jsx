import { useState, useEffect } from 'react'

function App() {
  const [sourceDir, setSourceDir] = useState("C:\\Users\\karth\\OneDrive\\Desktop\\smartphoto organizer\\input_photos")
  const [destDir, setDestDir] = useState("C:\\Users\\karth\\OneDrive\\Desktop\\smartphoto organizer\\organized_photos")
  const [status, setStatus] = useState({ status: 'idle', processed_count: 0, total_found: 0, current_file: '' })
  const [logs, setLogs] = useState([])
  const [searchQuery, setSearchQuery] = useState("")
  const [searchResults, setSearchResults] = useState([])
  const [isSearching, setIsSearching] = useState(false)

  // History state for Gallery
  const [history, setHistory] = useState([])
  const [selectedImage, setSelectedImage] = useState(null)

  const fetchHistory = async () => {
    try {
      const res = await fetch('/api/history')
      if (res.ok) {
        const data = await res.json()
        setHistory(data)
      }
    } catch (e) {
      console.error(e)
    }
  }

  const appendLog = (msg) => {
    setLogs(prev => [msg, ...prev].slice(0, 10))
  }

  const browse = async (setter) => {
    try {
      const res = await fetch('/api/browse', { method: 'POST' })
      const data = await res.json()
      if (data.path) setter(data.path)
    } catch (e) {
      alert("Browse failed: " + e)
    }
  }

  const start = async (dryRun) => {
    try {
      const res = await fetch('/api/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ source_dir: sourceDir, destination_dir: destDir, dry_run: dryRun })
      })
      if (!res.ok) {
        const err = await res.json()
        alert(err.detail)
        return
      }
      appendLog(`Started ${dryRun ? 'Simulation' : 'Organization'}...`)
    } catch (e) {
      alert(e)
    }
  }

  const handleSearch = async (e) => {
    if (e.key === 'Enter') {
      setIsSearching(true)
      try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(searchQuery)}`)
        const data = await res.json()
        setSearchResults(data)
      } catch (e) {
        alert("Search failed: " + e)
      } finally {
        setIsSearching(false)
      }
    }
  }

  // Poll status and history
  useEffect(() => {
    fetchHistory() // Initial load
    const interval = setInterval(async () => {
      try {
        const res = await fetch('/api/status')
        if (res.ok) {
          const data = await res.json()
          setStatus(data)
          if (data.status === 'running' || data.status === 'scanning') {
            if (data.current_file) appendLog(`Processing: ${data.current_file}`)
          }
        }
        // Poll history
        fetchHistory()
      } catch (e) {
        // ignore errors while polling
      }
    }, 1000)
    return () => clearInterval(interval)
  }, [])

  const progress = status.total_found > 0 ? (status.processed_count / status.total_found) * 100 : 0

  // Helper to determine active path
  const getImagePath = (item) => {
    // If moved, the file is at new_path. If dry_run, it's at original_path.
    // We prefer new_path if it exists and isn't empty.
    if (item.status === 'moved' || item.status === 'success') {
      return item.new_path
    }
    return item.original_path
  }

  return (
    <div className="min-h-screen bg-background text-textPrimary p-8 flex flex-col items-center">
      {/* Lightbox Modal */}
      {selectedImage && (
        <div className="fixed inset-0 z-50 bg-black/90 flex items-center justify-center p-4" onClick={() => setSelectedImage(null)}>
          <div className="relative max-w-5xl max-h-screen">
            <img
              src={`/api/image?path=${encodeURIComponent(getImagePath(selectedImage))}`}
              className="max-h-[90vh] max-w-full object-contain rounded-lg shadow-2xl"
            />
            <div className="absolute bottom-[-3rem] left-0 right-0 text-center text-white">
              <p className="font-bold text-lg">{selectedImage.category}</p>
              <p className="text-sm text-gray-400 font-mono">{getImagePath(selectedImage)}</p>
            </div>
            <button
              className="absolute top-[-2rem] right-[-2rem] text-white text-4xl hover:text-accent"
              onClick={() => setSelectedImage(null)}
            >
              &times;
            </button>
          </div>
        </div>
      )}

      <header className="mb-8 text-center">
        <h1 className="text-4xl font-bold bg-gradient-to-r from-accent to-purple-400 bg-clip-text text-transparent mb-2">
          Smart Photo Organizer
        </h1>
        <p className="text-textSecondary">Next Level Privacy-First Gallery Manager</p>
      </header>

      <div className="w-full max-w-6xl bg-surface p-8 rounded-2xl shadow-2xl space-y-8">

        {/* Search Section */}
        <div className="bg-background/50 p-4 rounded-xl border border-gray-700">
          <label className="block text-sm text-textSecondary mb-2 font-semibold">Semantic Search</label>
          <div className="relative">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyDown={handleSearch}
              className="w-full bg-background border border-gray-600 rounded-lg pl-4 pr-10 py-3 focus:outline-none focus:border-accent transition-all"
              placeholder="Search e.g. 'dog on beach', 'passport', 'wedding'..."
            />
            <div className="absolute right-3 top-3 text-gray-500">
              {isSearching ? '...' : '🔍'}
            </div>
          </div>

          {/* Search Results Grid */}
          {searchResults.length > 0 && (
            <div className="mt-4">
              <h3 className="text-sm text-textSecondary mb-2">Found {searchResults.length} matches</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4 max-h-96 overflow-y-auto pr-2">
                {searchResults.map((item, idx) => (
                  <div key={idx} className="bg-background p-2 rounded-lg border border-gray-800 flex flex-col gap-2 group cursor-pointer" onClick={() => setSelectedImage({ original_path: item.path, status: 'dry_run', category: item.category, new_path: item.path })}>
                    <div className="aspect-square rounded-md overflow-hidden bg-gray-900 relative">
                      <img
                        src={`/api/image?path=${encodeURIComponent(item.path)}`}
                        className="w-full h-full object-cover group-hover:scale-105 transition-transform"
                        onError={(e) => e.target.style.display = 'none'}
                      />
                    </div>
                    <div className="truncate">
                      <div className="font-medium text-xs truncate" title={item.category}>{item.category}</div>
                      <div className="text-xs text-textSecondary truncate">{Math.round(item.score * 100)}% Match</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Controls & Status Bar */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-4">
            {/* Input Directories */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm text-textSecondary mb-2">Source Directory</label>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={sourceDir}
                    onChange={(e) => setSourceDir(e.target.value)}
                    className="flex-1 bg-background border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-accent transition-colors"
                  />
                  <button onClick={() => browse(setSourceDir)} className="bg-gray-700 hover:bg-gray-600 px-3 py-2 rounded-lg text-sm">Browse</button>
                </div>
              </div>
              <div>
                <label className="block text-sm text-textSecondary mb-2">Destination Directory</label>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={destDir}
                    onChange={(e) => setDestDir(e.target.value)}
                    className="flex-1 bg-background border border-gray-700 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-accent transition-colors"
                  />
                  <button onClick={() => browse(setDestDir)} className="bg-gray-700 hover:bg-gray-600 px-3 py-2 rounded-lg text-sm">Browse</button>
                </div>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-col justify-end gap-2">
            <button
              onClick={() => start(true)}
              disabled={status.status === 'running'}
              className="w-full bg-surface border border-accent text-accent hover:bg-accent/10 py-3 rounded-xl font-bold transition-all disabled:opacity-50"
            >
              Run Simulation
            </button>
            <button
              onClick={() => start(false)}
              disabled={status.status === 'running'}
              className="w-full bg-gradient-to-r from-accent to-indigo-600 hover:opacity-90 py-3 rounded-xl font-bold shadow-lg shadow-accent/20 transition-all disabled:opacity-50"
            >
              Start Organization
            </button>
          </div>
        </div>

        {/* Status Bar */}
        <div className="bg-background rounded-xl p-4 border border-gray-800">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-semibold text-textSecondary uppercase flex items-center gap-2">
              {status.status}
              {status.status === 'running' && <span className="w-2 h-2 rounded-full bg-success animate-pulse" />}
            </span>
            <span className="text-xs font-mono">{status.processed_count} / {status.total_found}</span>
          </div>
          <div className="h-1 bg-gray-800 rounded-full overflow-hidden">
            <div className="h-full bg-success transition-all duration-300" style={{ width: `${progress}%` }} />
          </div>
          {status.current_file && <div className="text-xs text-gray-500 mt-2 truncate">Processing: {status.current_file}</div>}
        </div>

        {/* RESULTS GALLERY */}
        <div className="space-y-4">
          <h3 className="text-xl font-bold flex items-center gap-2">
            Recently Organized
          </h3>

          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {history.map((item, i) => (
              <div
                key={i}
                onClick={() => setSelectedImage(item)}
                className="group relative aspect-[4/5] bg-gray-900 rounded-xl overflow-hidden border border-gray-800 hover:border-accent transition-all cursor-pointer shadow-lg hover:shadow-accent/20"
              >
                <img
                  src={`/api/image?path=${encodeURIComponent(getImagePath(item))}`}
                  className="w-full h-full object-cover opacity-80 group-hover:opacity-100 transition-opacity"
                  loading="lazy"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/20 to-transparent p-3 flex flex-col justify-end">
                  <div className="text-xs font-bold text-accent uppercase tracking-wider mb-0.5 truncate" title={item.category}>
                    {item.category.split('/').pop()}
                  </div>
                  <div className="text-[10px] text-gray-400 truncate" title={item.new_path}>
                    {item.status.toUpperCase()}
                  </div>
                </div>
                {item.category.includes('/') && (
                  <div className="absolute top-2 right-2 bg-black/60 backdrop-blur-md px-2 py-1 rounded text-[10px] border border-white/10 uppercase font-bold">
                    {item.category.split('/')[0].substring(0, 3)}
                  </div>
                )}
                {/* View Icon on Hover */}
                <div className="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                  <span className="text-2xl">👁️</span>
                </div>
              </div>
            ))}
          </div>
          {history.length === 0 && (
            <div className="py-12 text-center text-gray-600 dashed border border-gray-800 rounded-xl">
              No logs yet. Run a simulation to see the gallery!
            </div>
          )}
        </div>

      </div>
    </div>
  )
}

export default App
