// 掛川ライフハック 検索スコアリング（構造化キーワード方式）
// title/synonyms/category/lead のみを対象にし、本文全文は評価しない。
// ブラウザ（search-app.js）と Node（scripts/test-search.mjs）の双方から同一ロジックを import する。

const WEIGHTS = { title: 3.0, synonyms: 2.5, category: 1.5, lead: 0.5 };
const SHORT_QUERY_MAX = 4;

export function normalizeQuery(text) {
  return (text || '')
    .normalize('NFKC')
    .toLowerCase()
    .replace(/[ァ-ヶ]/g, c => String.fromCharCode(c.charCodeAt(0) - 96))
    .replace(/塵芥/g, 'ごみ')
    .replace(/子ども|子供/g, 'こども')
    .replace(/引っ?越(?:し)?/g, '引越')
    .replace(/空家/g, '空き家')
    .replace(/\s+/g, '')
    .replace(/[・、，,／/]/g, '');
}

function fieldMatchScore(fieldText, compactQuery, weight, allowNgram) {
  const norm = normalizeQuery(fieldText);
  if (!norm || !compactQuery) return 0;
  if (norm === compactQuery) return weight * 4;
  if (norm.includes(compactQuery)) return weight * 2;
  if (!allowNgram) return 0;

  // 部分一致（N-gram）は誤爆を避けるため大幅に減衰させたフォールバック
  const maxSize = Math.min(4, compactQuery.length);
  let best = 0;
  for (let size = maxSize; size >= 2; size--) {
    for (let i = 0; i <= compactQuery.length - size; i++) {
      const part = compactQuery.slice(i, i + size);
      if (norm.includes(part)) {
        best = Math.max(best, size);
      }
    }
    if (best) break;
  }
  return best ? weight * 0.3 * best : 0;
}

/**
 * @param {{title:string, category:string, synonyms:string[], lead:string}} item
 * @param {string} rawQuery
 */
export function scoreItem(item, rawQuery) {
  // Strip the municipality only when another term specifies the intent.
  const q = String(rawQuery || '').normalize('NFKC').trim().slice(0, 80);
  const local = q.replace(/^掛川市(?:の)?[\s　]*(?=.+)/, '').trim() || q;
  const compact = normalizeQuery(local);
  if (!compact) return 0;
  const isShort = compact.length <= SHORT_QUERY_MAX;

  let synonymScore = 0;
  for (const syn of item.synonyms || []) {
    synonymScore = Math.max(synonymScore, fieldMatchScore(syn, compact, WEIGHTS.synonyms, true));
  }
  const titleScore = fieldMatchScore(item.title, compact, WEIGHTS.title, true);
  const categoryScore = fieldMatchScore(item.category, compact, WEIGHTS.category, isShort ? false : true);
  // 短語入力時は synonyms/title の完全一致・前方一致を最優先し、lead 由来の弱いN-gram一致は使わない
  const leadScore = fieldMatchScore(item.lead, compact, WEIGHTS.lead, !isShort);

  // Do not reward a coincidental two-character fragment over a multi-word match.
  const fields = [item.title, ...(item.synonyms || []), item.category, item.lead].map(normalizeQuery);
  const tokens = local.split(/[\s、,／/]+/).map(normalizeQuery).filter(Boolean);
  const exact = fields.slice(0, 1 + (item.synonyms || []).length).some(s => s === compact);
  const all = tokens.length > 1 && tokens.every(word => fields.some(s => s.includes(word)));
  const total = synonymScore + titleScore + categoryScore + leadScore;
  if (exact) return total + 22;
  if (all) return total + 14;
  if (!fields.some(s => s.includes(compact))) {
    if (tokens.length > 1 && !tokens.some(word => fields.some(s => s.includes(word)))) return 0;
    return total * 0.47;
  }
  return total;
}

/**
 * @param {Array} items search-index.json の配列
 * @param {string} rawQuery
 * @param {{limit?: number, threshold?: number}} opts
 */
export function searchTopics(items, rawQuery, opts = {}) {
  const limit = opts.limit ?? 8;
  const threshold = opts.threshold ?? 1.0;
  return items
    .map((item) => ({ item, score: scoreItem(item, rawQuery) }))
    .filter((r) => r.score >= threshold)
    .sort((a, b) => b.score - a.score)
    .slice(0, limit)
    .map((r) => ({ ...r.item, score: r.score }));
}
