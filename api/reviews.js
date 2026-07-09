// Emula o endpoint /havan_review/review/index (mesma logica do serve.py)
const fs = require('fs');
const path = require('path');

const EMPTY = { ratings: [], summary: '', items: [] };

module.exports = (req, res) => {
  const q = req.query || {};
  const sku = String(q.sku || '').replace(/[^\w-]/g, '');
  const page = String(q.page || '1').replace(/[^\d]/g, '') || '1';
  const sort = String(q.sort_order_criteria || 'SCORE').toUpperCase().replace(/[^\w]/g, '');
  const media = q.has_media === 'true';

  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Content-Type', 'application/json; charset=utf-8');

  const base = path.join(process.cwd(), 'reviews', sku);
  let fp = path.join(base, sort + (media ? '_media' : '') + '_p' + page + '.json');
  if (!fs.existsSync(fp) && media) fp = path.join(base, sort + '_media_p1.json');

  if (sku && fs.existsSync(fp)) {
    res.status(200).send(fs.readFileSync(fp, 'utf8'));
  } else {
    res.status(200).json(EMPTY);
  }
};
