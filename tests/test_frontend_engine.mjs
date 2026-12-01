import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const Engine = require('../public/forge-engine.js');

test('5-ratio 300 DPI matrix and greedy 18MB ZIP bin-packing match backend', () => {
  assert.equal(Engine.VERSION, '2.7.0');
  const manifest = Engine.generateManifest('Celestial Obsidian Horizon', '1nc0gn30');
  assert.equal(manifest.total_files, 6);
  assert.equal(manifest.files.length, 5);
  assert.equal(manifest.total_estimated_size_mb, 36.1);

  const plan = manifest.etsy_delivery_plan;
  assert.equal(plan.etsy_direct_upload_viable, true);
  assert.equal(plan.total_zip_archives, 2);
  for (const b of plan.bundles) {
    assert.ok(b.bundle_size_mb <= 20.0, `Bundle exceeded 20MB: ${b.bundle_size_mb}`);
    assert.equal(b.fits_etsy_limit, true);
  }
});

test('Etsy 13-tag SEO generator enforces <=20 char tags and accurate fee math', () => {
  for (const niche of ['abstract', 'botanical', 'landscape', 'geometric']) {
    const listing = Engine.generateEtsyListing('Terracotta Arch', niche, 6.99);
    assert.equal(listing.tags_count, 13);
    assert.equal(listing.tags.length, 13);
    assert.ok(listing.title.length <= 140);
    for (const tag of listing.tags) {
      assert.ok(tag.length > 0 && tag.length <= 20, `Invalid tag length: ${tag}`);
    }
    assert.equal(listing.economics.retail_price_usd, 6.99);
    assert.ok(listing.economics.profit_margin_percentage > 80);
  }
});

test('300 DPI auditor classifies museum, commercial, acceptable, and deficient', () => {
  assert.equal(Engine.validateDpiQuality(7200, 10800, 24, 36).rating, 'MUSEUM_GRADE');
  assert.equal(Engine.validateDpiQuality(6000, 9000, 24, 36).rating, 'COMMERCIAL_EXCELLENT');
  assert.equal(Engine.validateDpiQuality(4800, 7200, 24, 36).rating, 'ACCEPTABLE');
  assert.equal(Engine.validateDpiQuality(1200, 1800, 24, 36).rating, 'DEFICIENT');
});

test('Buyer printing guide and pure-JS stored PKZIP builder produce valid outputs', () => {
  const guide = Engine.generatePrintingGuide('Horizon Study', 'NullAI Studio');
  assert.match(guide.content, /PRINTING & FRAMING GUIDE/);
  assert.match(guide.content, /2:3 Ratio/);

  const zipBytes = Engine.buildStoredZipBytes([
    { name: 'manifest.json', data: '{"ok":true}' },
    { name: 'PRINTING_GUIDE.md', data: guide.content },
  ]);
  // PKZIP local header magic 0x50 0x4B 0x03 0x04
  assert.equal(zipBytes[0], 0x50);
  assert.equal(zipBytes[1], 0x4b);
  assert.equal(zipBytes[2], 0x03);
  assert.equal(zipBytes[3], 0x04);
});
