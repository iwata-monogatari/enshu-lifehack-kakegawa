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
    .replace(/片づけ/g, '片付け')
    .replace(/(?:を|の)?(解体|除却|片付け|管理|処分|相談)(?:したい|する|たい)?/g, '$1')
    .replace(/(?:を|の)?(?:売りたい|売る|売却(?:したい)?)/g, '売却')
    .replace(/[・、，,／/]/g, '');
}

function fieldMatchScore(norm, compactQuery, weight, allowNgram) {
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
  // 「掛川の」「掛川市で」などを除く。掛川城・掛川駅・市役所などの名称は残す。
  const q = String(rawQuery || '').normalize('NFKC').trim().slice(0, 80);
  const local = q.replace(/^(?:静岡県)?掛川(?:市(?!役所|立|民|長|議|税|道|街)(?:内)?[ので]?|[ので]|\s+|(?=市役所))\s*(?=\S)/, '') || q;
  const compact = normalizeQuery(local);
  if (!compact) return 0;
  const isShort = compact.length <= SHORT_QUERY_MAX;
  const title = normalizeQuery(item.title);
  const synonyms = (item.synonyms || []).map(normalizeQuery);
  const category = normalizeQuery(item.category);
  const lead = normalizeQuery(item.lead);
  const fields = [title, ...synonyms, category, lead];

  // 「売りたい」など動作だけの部分一致で、実家の検索に農地の手続きが混ざるのを防ぐ。
  const intent = compact.match(/(空き家|実家|親の家|自宅|戸建て|不動産|農地|田んぼ|畑|土地|家)(売却|解体|除却|片付け|管理|処分)/);
  if (intent?.[2] === '売却' && !compact.includes('と' + intent[0]) && !fields.some(s => s.includes(intent[1]))) return 0;

  let synonymScore = 0;
  for (const syn of synonyms) {
    synonymScore = Math.max(synonymScore, fieldMatchScore(syn, compact, WEIGHTS.synonyms, true));
  }
  const titleScore = fieldMatchScore(title, compact, WEIGHTS.title, true);
  const categoryScore = fieldMatchScore(category, compact, WEIGHTS.category, !isShort);
  // 短語入力時は synonyms/title の完全一致・前方一致を最優先し、lead 由来の弱いN-gram一致は使わない
  const leadScore = fieldMatchScore(lead, compact, WEIGHTS.lead, !isShort);

  // 助詞や前置きのある質問でも、対象と動作の両方が一致する記事を優先する。
  const phrase = intent?.[0];
  const onTopic = phrase && (title.includes(phrase) || synonyms.includes(phrase));
  const tokens = local.split(/[\s、,／/]+/).map(normalizeQuery).filter(Boolean);
  const exact = title === compact || synonyms.includes(compact);
  const all = tokens.length > 1 && tokens.every(word => fields.some(s => s.includes(word)));
  const total = synonymScore + titleScore + categoryScore + leadScore;
  if (exact) return total + 22;
  if (onTopic || all) return total + 14;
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
