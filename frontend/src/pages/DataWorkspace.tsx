import React, { useState, useRef } from 'react';
import {
  ArrowRight,
  CheckCircle2,
  Download,
  FileSpreadsheet,
  Layers,
  RefreshCw,
  Search,
  UploadCloud,
} from 'lucide-react';
import { DatasetDetail, DatasetSummary } from '../types';
import { api } from '../services/api';
import { ErrorAlert } from '../components/ErrorAlert';

interface DataWorkspaceProps {
  currentDataset: DatasetDetail | null;
  onSelectDataset: (dataset: DatasetDetail) => void;
  onNavigateTab: (tab: string, params?: any) => void;
}

export const DataWorkspace: React.FC<DataWorkspaceProps> = ({
  currentDataset,
  onSelectDataset,
  onNavigateTab,
}) => {
  const [, setDatasetsList] = useState<DatasetSummary[]>([]);
  const [isPreprocessing, setIsPreprocessing] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // Column Mappings State (dynamically populated from dataset inspection)
  const [timeCol, setTimeCol] = useState<string>('');
  const [targetCol, setTargetCol] = useState<string>('');
  const [locationCol, setLocationCol] = useState<string>('None');

  // Preview Tabs
  const [previewTab, setPreviewTab] = useState<'cleaned' | 'raw' | 'validation'>('cleaned');
  const [searchTerm, setSearchTerm] = useState<string>('');

  const fileInputRef = useRef<HTMLInputElement>(null);

  // Load existing datasets on mount
  React.useEffect(() => {
    fetchDatasetsList();
  }, []);

  // Update mappings when current dataset changes
  React.useEffect(() => {
    if (currentDataset?.column_mapping) {
      const cols = currentDataset.raw_data?.length ? Object.keys(currentDataset.raw_data[0]) : [];
      setTimeCol(currentDataset.column_mapping.timeColumn || cols[0] || '');
      setTargetCol(currentDataset.column_mapping.targetColumn || cols[1] || cols[0] || '');
      setLocationCol(currentDataset.column_mapping.locationColumn || 'None');
    }
  }, [currentDataset]);

  const fetchDatasetsList = async () => {
    try {
      const list = await api.getDatasets();
      setDatasetsList(list);
      if (!currentDataset && list.length > 0) {
        const full = await api.getDataset(list[0].id);
        onSelectDataset(full);
      }
    } catch (err: any) {
      console.error(err);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.name.endsWith('.csv')) {
      setErrorMsg('Please upload a standard comma-separated (.csv) dataset file.');
      return;
    }

    setErrorMsg(null);
    try {
      const uploaded = await api.uploadDataset(file);
      setSuccessMsg(`Dataset "${uploaded.name}" imported successfully with ${uploaded.row_count} rows.`);
      onSelectDataset(uploaded);
      fetchDatasetsList();
    } catch (err: any) {
      setErrorMsg(err.message || 'CSV upload failed');
    } finally {
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleLoadSample = async (type: 'default' | 'high_risk' | 'moderate_risk' | 'low_risk') => {
    setErrorMsg(null);
    try {
      const sample = await api.loadSampleDataset(type);
      setSuccessMsg(`Sample survey "${sample.name}" loaded with ${sample.row_count} records.`);
      onSelectDataset(sample);
      fetchDatasetsList();
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to load sample dataset');
    }
  };

  const handleRunPreprocessing = async () => {
    if (!currentDataset) return;
    setIsPreprocessing(true);
    setErrorMsg(null);
    try {
      const updated = await api.preprocessDataset(currentDataset.id, {
        time_col: timeCol,
        target_col: targetCol,
        location_col: locationCol,
      });
      setSuccessMsg(`Dataset Preprocessing completed: ${updated.valid_row_count} valid records cleaned.`);
      onSelectDataset(updated);
      setPreviewTab('cleaned');
    } catch (err: any) {
      setErrorMsg(err.message || 'Preprocessing execution failed');
    } finally {
      setIsPreprocessing(false);
    }
  };

  const handleDownloadCleanCsv = () => {
    if (!currentDataset) return;
    const dataToExport = currentDataset.cleaned_data?.length ? currentDataset.cleaned_data : currentDataset.raw_data;
    if (!dataToExport || dataToExport.length === 0) return;

    const headers = Object.keys(dataToExport[0]);
    const csvRows = [headers.join(',')];
    dataToExport.forEach((row) => {
      const vals = headers.map((h) => {
        const val = row[h];
        return typeof val === 'string' && val.includes(',') ? `"${val}"` : val ?? '';
      });
      csvRows.push(vals.join(','));
    });

    const blob = new Blob([csvRows.join('\n')], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Cleaned_${currentDataset.name.replace(/\s+/g, '_')}.csv`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const rawRows = currentDataset?.raw_data || [];
  const cleanedRows = currentDataset?.cleaned_data || [];
  const validationErrors = currentDataset?.validation_errors || [];

  // Available column names for dropdowns
  const availableColumns = rawRows.length > 0 ? Object.keys(rawRows[0]) : ['Year', 'Segment', 'ShorelinePosition_m', 'Latitude', 'Longitude'];

  // Filtered rows for search
  const displayedRows = (previewTab === 'cleaned' ? (cleanedRows.length ? cleanedRows : rawRows) : rawRows).filter((r) => {
    if (!searchTerm) return true;
    return Object.values(r).some((val) => String(val).toLowerCase().includes(searchTerm.toLowerCase()));
  });

  return (
    <div className="space-y-5 sm:space-y-6">
      {/* Page Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-cyan-400">Data Processing Engine</span>
            <span className="rounded bg-cyan-950 px-2 py-0.5 text-[10px] font-mono text-cyan-300 border border-cyan-800/40">
              CSV Ingestion & Validation
            </span>
          </div>
          <h1 className="text-xl sm:text-2xl md:text-3xl font-extrabold text-white mt-1">Data Workspace</h1>
          <p className="text-xs text-slate-400">
            Upload field surveys, auto-detect time & coordinate columns, inspect row-level errors, and generate preprocessed datasets.
          </p>
        </div>

        {/* Quick Sample Dataset Selector Buttons */}
        <div className="flex flex-wrap items-center gap-1.5 sm:gap-2">
          <span className="text-[10px] sm:text-[11px] text-slate-400 font-medium w-full sm:w-auto">Quick Datasets:</span>
          <button
            onClick={() => handleLoadSample('default')}
            className="rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 px-2.5 py-1.5 text-xs font-medium border border-slate-700 transition-colors"
          >
            Multi-Segment
          </button>
          <button
            onClick={() => handleLoadSample('high_risk')}
            className="rounded-lg bg-red-950/50 hover:bg-red-900/50 text-red-300 px-2.5 py-1.5 text-xs font-medium border border-red-800/50 transition-colors"
          >
            High Risk (Vizag)
          </button>
          <button
            onClick={() => handleLoadSample('moderate_risk')}
            className="rounded-lg bg-amber-950/50 hover:bg-amber-900/50 text-amber-300 px-2.5 py-1.5 text-xs font-medium border border-amber-800/50 transition-colors"
          >
            Moderate (Marina)
          </button>
          <button
            onClick={() => handleLoadSample('low_risk')}
            className="rounded-lg bg-emerald-950/50 hover:bg-emerald-900/50 text-emerald-300 px-2.5 py-1.5 text-xs font-medium border border-emerald-800/50 transition-colors"
          >
            Low Risk (Malpe)
          </button>
        </div>
      </div>

      {/* Alerts */}
      {errorMsg && <ErrorAlert message={errorMsg} onDismiss={() => setErrorMsg(null)} />}
      {successMsg && (
        <div className="flex items-center justify-between rounded-xl bg-emerald-950/60 border border-emerald-800/80 p-3.5 sm:p-4 text-xs text-emerald-300 shadow-md">
          <div className="flex items-center gap-2.5">
            <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
            <span>{successMsg}</span>
          </div>
          <button onClick={() => setSuccessMsg(null)} className="text-emerald-400 hover:text-emerald-200">
            &times;
          </button>
        </div>
      )}

      {/* Upload Zone & Column Mapping Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 sm:gap-6">
        {/* Upload Card (5 cols on laptop) */}
        <div className="lg:col-span-5 flex flex-col rounded-2xl sm:rounded-3xl bg-[#0a1628] border border-slate-800 p-4 sm:p-6 shadow-xl space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-cyan-950 text-cyan-400 border border-cyan-800">
                <UploadCloud className="h-4 w-4" />
              </div>
              <h3 className="text-sm font-bold text-white">Import Survey Dataset</h3>
            </div>
            <span className="text-[11px] text-slate-400">CSV format</span>
          </div>

          {/* Drag & Drop Box / Mobile Touch Upload Box */}
          <div
            onClick={() => fileInputRef.current?.click()}
            className="cursor-pointer group flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-slate-700/80 hover:border-cyan-500 bg-slate-900/50 hover:bg-cyan-950/20 p-6 sm:p-8 text-center transition-all"
          >
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-800 group-hover:bg-cyan-900/60 text-cyan-400 shadow-inner transition-colors">
              <FileSpreadsheet className="h-6 w-6" />
            </div>
            <p className="mt-3 text-xs font-semibold text-slate-200">
              Tap or click to browse CSV file
            </p>
            <p className="text-[10px] sm:text-[11px] text-slate-400 mt-1">
              Supports Year, Shoreline Position, Segment, Coordinates
            </p>
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv"
              onChange={handleFileUpload}
              className="hidden"
            />
          </div>

          {/* Active Dataset Selection Info */}
          {currentDataset && (
            <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-3.5 sm:p-4 space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-400">Active Dataset:</span>
                <span className="font-semibold text-white truncate max-w-[170px] sm:max-w-[220px]" title={currentDataset.name}>
                  {currentDataset.name}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-400">Total Records:</span>
                <span className="font-mono font-bold text-slate-200">{currentDataset.row_count} rows</span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-400">Cleaned Valid Rows:</span>
                <span className="font-mono font-bold text-emerald-400">{currentDataset.valid_row_count || currentDataset.row_count} rows</span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-400">Discovered Segments:</span>
                <span className="text-cyan-300 font-medium truncate max-w-[170px] sm:max-w-[220px]">
                  {currentDataset.segments?.length ? currentDataset.segments.join(', ') : 'All Coastal Area'}
                </span>
              </div>
            </div>
          )}
        </div>

        {/* Column Mapping & Ingestion Preprocessor (7 cols on laptop) */}
        <div className="lg:col-span-7 flex flex-col justify-between rounded-2xl sm:rounded-3xl bg-[#0a1628] border border-slate-800 p-4 sm:p-6 shadow-xl space-y-4">
          <div>
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center gap-2">
                <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-blue-950 text-blue-400 border border-blue-800">
                  <Layers className="h-4 w-4" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-white">Dynamic Column Mapping</h3>
                  <p className="text-[10px] sm:text-[11px] text-slate-400">Map survey attributes for linear regression modeling</p>
                </div>
              </div>
              <span className="rounded-full bg-emerald-950 px-2.5 py-0.5 text-[10px] font-semibold text-emerald-400 border border-emerald-800/40">
                Auto-Matched
              </span>
            </div>

            {/* Mappings Form (1 col on mobile, 3 cols on sm+) */}
            <div className="mt-4 grid grid-cols-1 sm:grid-cols-3 gap-3">
              {/* Time Column */}
              <div className="space-y-1">
                <label className="text-[11px] font-semibold text-slate-300">
                  Time / Survey Year <span className="text-red-400">*</span>
                </label>
                <select
                  value={timeCol}
                  onChange={(e) => setTimeCol(e.target.value)}
                  className="w-full rounded-xl bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white focus:border-cyan-500 focus:outline-none"
                >
                  {availableColumns.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
                <span className="text-[10px] text-slate-500 block">X-Axis independent</span>
              </div>

              {/* Target Column */}
              <div className="space-y-1">
                <label className="text-[11px] font-semibold text-slate-300">
                  Shoreline Pos (m) <span className="text-red-400">*</span>
                </label>
                <select
                  value={targetCol}
                  onChange={(e) => setTargetCol(e.target.value)}
                  className="w-full rounded-xl bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white focus:border-cyan-500 focus:outline-none"
                >
                  {availableColumns.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
                <span className="text-[10px] text-slate-500 block">Y-Axis dependent</span>
              </div>

              {/* Location Column */}
              <div className="space-y-1">
                <label className="text-[11px] font-semibold text-slate-300">
                  Location / Segment
                </label>
                <select
                  value={locationCol}
                  onChange={(e) => setLocationCol(e.target.value)}
                  className="w-full rounded-xl bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white focus:border-cyan-500 focus:outline-none"
                >
                  <option value="None">None (Single Segment)</option>
                  {availableColumns.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
                <span className="text-[10px] text-slate-500 block">Reach grouping</span>
              </div>
            </div>
          </div>

          {/* Action Row (Responsive full width stack on mobile) */}
          <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-2.5 border-t border-slate-800 pt-4">
            <button
              onClick={handleRunPreprocessing}
              disabled={isPreprocessing || !currentDataset}
              className="flex items-center justify-center gap-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white px-5 py-2.5 text-xs font-bold shadow-lg shadow-cyan-600/30 transition-all disabled:opacity-50"
            >
              <RefreshCw className={`h-4 w-4 ${isPreprocessing ? 'animate-spin' : ''}`} />
              <span>{isPreprocessing ? 'Preprocessing...' : 'Run Data Preprocessing'}</span>
            </button>

            <button
              onClick={() => onNavigateTab('prediction', { datasetId: currentDataset?.id })}
              disabled={!currentDataset}
              className="flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white px-5 py-2.5 text-xs font-bold shadow-lg shadow-emerald-600/25 transition-all disabled:opacity-50"
            >
              <span>Send to Prediction Studio</span>
              <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Before / After Data Inspection Table & Validation Report */}
      <div className="rounded-2xl sm:rounded-3xl bg-[#0a1628] border border-slate-800 p-4 sm:p-6 shadow-xl space-y-4">
        {/* Table Toolbar */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-b border-slate-800 pb-4">
          {/* Tabs */}
          <div className="flex items-center gap-1 rounded-xl bg-slate-900 p-1 border border-slate-800 overflow-x-auto scrollbar-none">
            <button
              onClick={() => setPreviewTab('cleaned')}
              className={`shrink-0 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition-all ${
                previewTab === 'cleaned'
                  ? 'bg-cyan-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Cleaned ({cleanedRows.length || rawRows.length})
            </button>
            <button
              onClick={() => setPreviewTab('raw')}
              className={`shrink-0 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition-all ${
                previewTab === 'raw'
                  ? 'bg-cyan-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Raw ({rawRows.length})
            </button>
            <button
              onClick={() => setPreviewTab('validation')}
              className={`shrink-0 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition-all ${
                previewTab === 'validation'
                  ? 'bg-orange-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Issues ({validationErrors.length})
            </button>
          </div>

          {/* Search & Export Actions */}
          <div className="flex items-center gap-2">
            <div className="relative flex-1 sm:flex-initial">
              <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-500" />
              <input
                type="text"
                placeholder="Filter rows..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full sm:w-48 rounded-xl bg-slate-900 border border-slate-800 pl-8 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
              />
            </div>
            <button
              onClick={handleDownloadCleanCsv}
              disabled={!currentDataset}
              className="flex items-center gap-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-1.5 text-xs font-semibold border border-slate-700 transition-colors disabled:opacity-50 shrink-0"
            >
              <Download className="h-3.5 w-3.5 text-cyan-400" />
              <span>Export CSV</span>
            </button>
          </div>
        </div>

        {/* Tab 1 & 2: Data Rows Table */}
        {previewTab !== 'validation' ? (
          <div className="overflow-x-auto rounded-2xl border border-slate-800">
            {displayedRows.length > 0 ? (
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-900/90 text-slate-400 font-semibold uppercase text-[10px] tracking-wider border-b border-slate-800">
                  <tr>
                    <th className="py-2.5 px-3 sm:px-4">#</th>
                    {Object.keys(displayedRows[0])
                      .filter((k) => !k.startsWith('_'))
                      .map((header) => (
                        <th key={header} className="py-2.5 px-3 sm:px-4">
                          {header}
                        </th>
                      ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 bg-slate-950/40">
                  {displayedRows.slice(0, 50).map((row, idx) => (
                    <tr key={idx} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-2 px-3 sm:px-4 font-mono text-slate-500">{idx + 1}</td>
                      {Object.entries(row)
                        .filter(([k]) => !k.startsWith('_'))
                        .map(([, val], cIdx) => (
                          <td key={cIdx} className="py-2 px-3 sm:px-4 text-slate-200 font-mono">
                            {typeof val === 'number' ? val.toFixed(2) : String(val ?? '')}
                          </td>
                        ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <div className="p-8 text-center text-xs text-slate-500">
                No rows match the search query.
              </div>
            )}
          </div>
        ) : (
          /* Tab 3: Row-Level Validation Issues Table */
          <div className="overflow-x-auto rounded-2xl border border-slate-800">
            {validationErrors.length > 0 ? (
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-900/90 text-slate-400 font-semibold uppercase text-[10px] tracking-wider border-b border-slate-800">
                  <tr>
                    <th className="py-2.5 px-3 sm:px-4">Row</th>
                    <th className="py-2.5 px-3 sm:px-4">Column</th>
                    <th className="py-2.5 px-3 sm:px-4">Value</th>
                    <th className="py-2.5 px-3 sm:px-4">Validation Message</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 bg-slate-950/40">
                  {validationErrors.map((err, idx) => (
                    <tr key={idx} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-2 px-3 sm:px-4 font-mono font-bold text-amber-400">{err.row}</td>
                      <td className="py-2 px-3 sm:px-4 font-semibold text-slate-200">{err.column}</td>
                      <td className="py-2 px-3 sm:px-4 font-mono text-red-400">{String(err.value)}</td>
                      <td className="py-2 px-3 sm:px-4 text-slate-300">{err.message}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <div className="p-8 text-center text-xs text-emerald-400 flex flex-col items-center gap-2">
                <CheckCircle2 className="h-6 w-6 text-emerald-400" />
                <span>Zero validation errors detected. All rows satisfy schema and range criteria.</span>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
