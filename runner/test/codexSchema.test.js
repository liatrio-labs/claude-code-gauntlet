import { test } from 'node:test';
import assert from 'node:assert/strict';
import '../../workflows/src/run.js';
import { AGENT_CALLS } from '../../workflows/src/agentCalls.js';
import { schemaErrors } from '../../workflows/host/pipelineHost.js';
import { fromStrict, toStrict } from '../codex/strictSchema.js';

// Calls that only run a command or write a file. The runner does that work itself.
const HELPERS = ['discover:plan', 'refutations', 'verify', 'persist:writer', 'persist:entries', 'persist:assemble'];
const requests = AGENT_CALLS.filter((call) => !HELPERS.includes(call.name))
  .flatMap((call) => call.variants().map((inputs, index) => ({ name: `${call.name}[${index}]`, schema: call.schemaFor(...inputs) })));

const ALLOWED = new Set(['type', 'description', 'enum', 'const', 'pattern', 'minLength', 'maxLength', 'minimum', 'maximum',
  'minItems', 'maxItems', 'properties', 'required', 'additionalProperties', 'items', 'anyOf']);

function assertStrict(schema, path) {
  assert.ok(schema.type || schema.anyOf, `${path}: type`);
  for (const key of Object.keys(schema)) assert.ok(ALLOWED.has(key), `${path}: ${key}`);
  if (schema.type === 'object') {
    assert.equal(schema.additionalProperties, false, path);
    assert.deepEqual(schema.required, Object.keys(schema.properties), path);
  }
  for (const [key, value] of Object.entries(schema.properties ?? {})) assertStrict(value, `${path}.${key}`);
  if (schema.items) assertStrict(schema.items, `${path}[]`);
  for (const [index, branch] of (schema.anyOf ?? []).entries()) assertStrict(branch, `${path}|${index}`);
}

// Every answer shape a strict schema allows: each branch once, with optional fields filled or null.
function answers(schema, absent) {
  if (schema.anyOf) {
    const nullable = schema.anyOf.some((branch) => branch.type === 'null');
    if (nullable && absent) return [null];
    return schema.anyOf.filter((branch) => branch.type !== 'null').flatMap((branch) => answers(branch, absent));
  }
  if ('const' in schema) return [schema.const];
  if (schema.enum) return [schema.enum[0]];
  const type = [schema.type].flat()[0];
  if (type === 'object') {
    const fields = Object.entries(schema.properties).map(([key, value]) => [key, answers(value, absent)]);
    const count = Math.max(...fields.map(([, values]) => values.length));
    return Array.from({ length: count }, (_, index) => Object.fromEntries(fields.map(([key, values]) => [key, values[index % values.length]])));
  }
  if (type === 'array') {
    const items = answers(schema.items, absent);
    return items.map((item) => Array(Math.max(1, schema.minItems ?? 0)).fill(item));
  }
  if (type === 'string') return ['x'.repeat(Math.max(1, schema.minLength ?? 0))];
  if (type === 'boolean') return [true];
  return type === 'null' ? [null] : [schema.minimum ?? 1];
}

test('every model call has a strict schema, and its answers satisfy the original', () => {
  assert.ok(requests.length > 15);
  for (const { name, schema } of requests) {
    const strict = toStrict(schema);
    assertStrict(strict.schema, name);
    assert.equal(strict.schema.anyOf, undefined, name);
    for (const answer of answers(strict.schema, false)) {
      assert.deepEqual(schemaErrors(fromStrict(answer, schema), schema), [], `${name}: every field filled`);
    }
    // With a dropped conditional rule, leaving a field out can break the original.
    if (!strict.lossy) {
      for (const answer of answers(strict.schema, true)) {
        assert.deepEqual(schemaErrors(fromStrict(answer, schema), schema), [], `${name}: optional fields null`);
      }
    }
  }
});

test('a dropped null means absent only where the original has no null of its own', () => {
  const schema = { type: 'object', required: ['must'], properties: {
    must: { type: 'string' }, may: { type: 'string' }, open: { type: ['string', 'null'] },
  } };
  assert.deepEqual(fromStrict({ must: 'a', may: null, open: null }, schema), { must: 'a', open: null });
  const broken = fromStrict({ must: null, may: null, open: null }, schema);
  assert.deepEqual(broken, { must: null, open: null });
  assert.notDeepEqual(schemaErrors(broken, schema), []);
});

test('a rule the strict form cannot say is reported', () => {
  const schema = { type: 'object', properties: { a: { type: 'string' } } };
  assert.equal(toStrict(schema).lossy, false);
  assert.equal(toStrict({ ...schema, allOf: [{ required: ['a'] }] }).lossy, true);
  assert.equal(toStrict({ ...schema, anyOf: [{ required: ['a'] }] }).lossy, true);
  const branch = { type: 'object', properties: { a: { type: 'string' } } };
  assert.equal(toStrict({ oneOf: [branch] }).lossy, false);
  assert.equal(toStrict({ oneOf: [branch], not: { required: ['a'] } }).lossy, true);
  assert.deepEqual(toStrict({ enum: ['low'] }).schema, { type: 'string', enum: ['low'] });
  assert.throws(() => toStrict({ type: 'object', properties: { open: { type: 'object' } } }), /no strict form/);
});

test('an answer is decoded by the alternative it fits', () => {
  const branch = (claim, properties) => ({ type: 'object', required: ['claim'], properties: { claim: { type: 'string', const: claim }, ...properties } });
  const schema = { oneOf: [branch('refuted', {}), branch('confirmed', { condition: { type: 'string' } })] };
  assert.deepEqual(fromStrict({ claim: 'confirmed', condition: null }, schema), { claim: 'confirmed' });
});
