import React, { useState, useMemo } from 'react';
import { Search, Filter, Code, ExternalLink, ArrowUpDown } from 'lucide-react';

const SubmissionsTable = ({ submissions = [], onSelectSubmission, loading, error }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [verdictFilter, setVerdictFilter] = useState('ALL');
  const [languageFilter, setLanguageFilter] = useState('ALL');

  const [platformFilter, setPlatformFilter] = useState('ALL');

  // Filtered submissions
  const filteredData = useMemo(() => {
    return submissions.filter((sub) => {
      const matchesSearch =
        sub.problem_title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        sub.problem_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
        (sub.tags && sub.tags.some((t) => t.toLowerCase().includes(searchTerm.toLowerCase())));

      const matchesPlatform =
        platformFilter === 'ALL' || sub.platform.toLowerCase() === platformFilter.toLowerCase();

      const matchesVerdict =
        verdictFilter === 'ALL' || sub.verdict === verdictFilter;

      const matchesLanguage =
        languageFilter === 'ALL' || sub.language.toLowerCase() === languageFilter.toLowerCase();

      return matchesSearch && matchesPlatform && matchesVerdict && matchesLanguage;
    });
  }, [submissions, searchTerm, platformFilter, verdictFilter, languageFilter]);

  if (loading) {
    return (
      <div style={styles.stateContainer}>
        <div style={styles.spinner} />
        <p style={{ color: 'var(--muted)', marginTop: '1rem' }}>Loading submissions…</p>
      </div>
    );
  }

  if (error) {
    return (
      <div style={styles.stateContainer}>
        <p style={{ color: '#ba334f' }}>Error loading submissions: {error}</p>
      </div>
    );
  }

  return (
    <div className="glass-panel" style={styles.container}>
      {/* Search & Filter Toolbar */}
      <div style={styles.toolbar}>
        <div style={styles.searchBox}>
          <Search size={16} color="var(--muted)" />
          <input
            type="text"
            placeholder="Search by problem name, ID, or tag..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={styles.searchInput}
          />
        </div>

        <div style={styles.filterGroup}>
          <Filter size={16} color="var(--muted)" />
          <select
            value={platformFilter}
            onChange={(e) => setPlatformFilter(e.target.value)}
            style={styles.selectInput}
          >
            <option value="ALL">All Platforms</option>
            <option value="codeforces">Codeforces</option>
            <option value="leetcode">LeetCode</option>
            <option value="codechef">CodeChef</option>
          </select>


          <select
            value={verdictFilter}
            onChange={(e) => setVerdictFilter(e.target.value)}
            style={styles.selectInput}
          >
            <option value="ALL">All Verdicts</option>
            <option value="ACCEPTED">ACCEPTED</option>
            <option value="WRONG_ANSWER">WRONG ANSWER</option>
            <option value="TIME_LIMIT_EXCEEDED">TIME LIMIT EXCEEDED</option>
          </select>

          <select
            value={languageFilter}
            onChange={(e) => setLanguageFilter(e.target.value)}
            style={styles.selectInput}
          >
            <option value="ALL">All Languages</option>
            <option value="cpp">C++</option>
            <option value="python">Python</option>
            <option value="java">Java</option>
          </select>
        </div>
      </div>

      {/* Table */}
      {filteredData.length === 0 ? (
        <div style={styles.emptyState}>
          <Code size={36} color="#4b5563" />
          <p style={{ color: 'var(--muted)', fontWeight: '500' }}>No submissions found matching your filters.</p>
          {submissions.length === 0 && (
            <p style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>
              Connect your Codeforces handle above and click <strong>Sync Submissions</strong> to import your history.
            </p>
          )}
        </div>
      ) : (
        <div style={styles.tableWrapper}>
          <table style={styles.table}>
            <thead>
              <tr style={styles.thRow}>
                <th style={styles.th}>Platform</th>
                <th style={styles.th}>Problem Name & ID</th>
                <th style={styles.th}>Verdict</th>
                <th style={styles.th}>Language</th>
                <th style={styles.th}>Difficulty</th>
                <th style={styles.th}>Submitted Date</th>
                <th style={styles.th}>Action</th>
              </tr>
            </thead>
            <tbody>
              {filteredData.map((sub) => (
                <tr
                  key={sub.id}
                  style={styles.tr}
                  onClick={() => onSelectSubmission(sub)}
                >
                  <td style={styles.td}>
                    <span className="badge badge-platform">{sub.platform}</span>
                  </td>
                  <td style={styles.td}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', flexWrap: 'wrap' }}>
                      <span style={{ fontWeight: '600', color: 'var(--ink)' }}>
                        {sub.problem_title}
                      </span>
                      {(() => {
                        const hasCode =
                          sub.has_source_code !== undefined
                            ? sub.has_source_code
                            : sub.code_source !== 'api_metadata' &&
                              sub.code &&
                              !sub.code.startsWith('// Source code not provided');
                        return (
                          <span
                            style={{
                              padding: '0.1rem 0.4rem',
                              borderRadius: '4px',
                              fontSize: '0.68rem',
                              fontWeight: '600',
                              background: hasCode ? '#e4f7f2' : 'rgba(245, 158, 11, 0.15)',
                              color: hasCode ? '#08735c' : '#975111',
                              border: hasCode
                                ? '1px solid rgba(16, 185, 129, 0.3)'
                                : '1px solid rgba(245, 158, 11, 0.3)',
                            }}
                          >
                            {hasCode ? 'Code Attached' : 'Metadata Only'}
                          </span>
                        );
                      })()}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--muted)' }}>
                      Code: {sub.problem_id}
                    </div>
                  </td>
                  <td style={styles.td}>
                    <span
                      className={`badge ${
                        sub.verdict === 'ACCEPTED' ? 'badge-accepted' : 'badge-wrong'
                      }`}
                    >
                      {sub.verdict}
                    </span>
                  </td>
                  <td style={styles.td}>
                    <span style={styles.langTag}>{sub.language}</span>
                  </td>
                  <td style={styles.td}>
                    {sub.difficulty ? (
                      <span style={styles.diffBadge}>{sub.difficulty}</span>
                    ) : (
                      <span style={{ color: 'var(--muted)' }}>-</span>
                    )}
                  </td>
                  <td style={styles.td}>
                    <span style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>
                      {new Date(sub.submitted_at).toLocaleDateString()}
                    </span>
                  </td>
                  <td style={styles.td}>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectSubmission(sub);
                      }}
                      className="btn-secondary"
                      style={{ padding: '0.35rem 0.75rem', fontSize: '0.8rem' }}
                    >
                      <Code size={14} />
                      View Code
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

const styles = {
  container: {
    padding: '1.25rem',
    display: 'flex',
    flexDirection: 'column',
    gap: '1rem',
  },
  toolbar: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: '1rem',
    flexWrap: 'wrap',
  },
  searchBox: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem',
    background: 'var(--paper)',
    border: '1px solid var(--line)',
    borderRadius: '8px',
    padding: '0.5rem 0.75rem',
    flex: 1,
    minWidth: '240px',
  },
  searchInput: {
    background: 'transparent',
    border: 'none',
    color: 'var(--ink)',
    width: '100%',
    outline: 'none',
    fontSize: '0.9rem',
    fontFamily: 'inherit',
  },
  filterGroup: {
    flexWrap: 'wrap',
    maxWidth: '100%',
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem',
  },
  selectInput: {
    maxWidth: '100%',
    background: 'var(--paper)',
    border: '1px solid var(--line)',
    color: 'var(--ink)',
    borderRadius: '6px',
    padding: '0.5rem 0.75rem',
    fontSize: '0.85rem',
    outline: 'none',
    cursor: 'pointer',
  },
  stateContainer: {
    padding: '3rem',
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
  },
  spinner: {
    width: '32px',
    height: '32px',
    border: '3px solid rgba(99, 102, 241, 0.2)',
    borderTopColor: '#6366f1',
    borderRadius: '50%',
    animation: 'spin 1s linear infinite',
  },
  emptyState: {
    padding: '3rem',
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '0.5rem',
    textAlign: 'center',
  },
  tableWrapper: {
    overflowX: 'auto',
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse',
    textAlign: 'left',
  },
  thRow: {
    borderBottom: '1px solid var(--line)',
  },
  th: {
    padding: '0.75rem 1rem',
    fontSize: '0.75rem',
    fontWeight: '600',
    color: 'var(--muted)',
    textTransform: 'uppercase',
    letterSpacing: '0.05em',
  },
  tr: {
    borderBottom: '1px solid rgba(255, 255, 255, 0.04)',
    cursor: 'pointer',
    transition: 'background 0.2s',
  },
  td: {
    padding: '0.9rem 1rem',
    fontSize: '0.875rem',
    verticalAlign: 'middle',
  },
  langTag: {
    fontFamily: 'var(--font-code)',
    fontSize: '0.8rem',
    background: 'var(--paper)',
    padding: '0.2rem 0.5rem',
    borderRadius: '4px',
    color: 'var(--muted)',
  },
  diffBadge: {
    fontSize: '0.8rem',
    fontWeight: '600',
    color: '#975111',
    background: 'rgba(245, 158, 11, 0.1)',
    padding: '0.15rem 0.5rem',
    borderRadius: '4px',
  },
};

export default SubmissionsTable;
