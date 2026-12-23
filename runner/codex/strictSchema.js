// Converts a pipeline schema to the strict form Codex accepts, and an answer back.
// Strict form has every property required, every object closed and an absent value sent as null.
import { schemaErrors } from '../../workflows/host/pipelineHost.js';

const COPIED = ['type', 'description', 'enum', 'const', 'pattern', 'minLength', 'maxLength', 'minimum', 'maximum', 'minItems', 'maxItems'];
const STRUCTURAL = ['properties', 'required', 'additionalProperties', 'items'];
// Dropping these changes nothing a model could act on.
const NOTES = ['$comment', 'title', 'default', '$schema'];
// The pipeline's alternatives repeat these from the object around them, so nothing is lost with it.
const REPEATED = ['type', 'description', 'oneOf', 'anyOf', ...STRUCTURAL, ...NOTES];

const isObject = (schema) => schema.type === 'object';
const acceptsNull = (schema) => schemaErrors(null, schema).length === 0;
// A full alternative stands for the whole object; a partial one only adds a rule to it.
const alternatives = (schema) => {
  const branches = schema.oneOf ?? schema.anyOf;
  return branches?.every((branch) => branch.type) ? branches : null;
};

// Returns { schema, lossy }. `lossy` means some rule could not be expressed, so the model has to
// be told it in words and the answer checked against the original.
export function toStrict(original) {
  let lossy = false;
  const convert = (schema) => {
    const branches = alternatives(schema);
    if (branches) {
      if ((schema.oneOf && schema.anyOf) || Object.keys(schema).some((key) => !REPEATED.includes(key))) lossy = true;
      return { ...(schema.description ? { description: schema.description } : {}), anyOf: branches.map(convert) };
    }
    const strict = {};
    if (!schema.type) {
      const values = schema.enum ?? ('const' in schema ? [schema.const] : []);
      if (!values.length || !values.every((value) => typeof value === 'string')) throw new Error('a schema without a type has no strict form');
      strict.type = 'string';
    }
    for (const [key, value] of Object.entries(schema)) {
      if (COPIED.includes(key)) strict[key] = value;
      else if (!STRUCTURAL.includes(key) && !NOTES.includes(key)) lossy = true;
    }
    if (isObject(schema)) {
      // An open object cannot be closed without losing what the pipeline wants from it.
      if (!Object.keys(schema.properties ?? {}).length) throw new Error('an object without properties has no strict form');
      strict.properties = Object.fromEntries(Object.entries(schema.properties).map(([key, value]) => {
        const converted = convert(value);
        const optional = !(schema.required ?? []).includes(key) && !acceptsNull(value);
        return [key, optional ? { anyOf: [converted, { type: 'null' }] } : converted];
      }));
      strict.required = Object.keys(schema.properties);
      strict.additionalProperties = false;
    }
    if (schema.items) strict.items = convert(schema.items);
    return strict;
  };
  const schema = convert(original);
  return { schema, lossy };
}

// Removes only the nulls that stand for an absent optional value. A null the original schema
// accepts carries meaning and stays, and so does one in a required field, for the check to reject.
export function fromStrict(value, schema) {
  if (value === null || typeof value !== 'object') return value;
  const branches = alternatives(schema);
  if (branches) {
    const decoded = branches.map((branch) => fromStrict(value, branch));
    return decoded.find((candidate, index) => !schemaErrors(candidate, branches[index]).length) ?? decoded[0];
  }
  if (Array.isArray(value)) return schema.items ? value.map((item) => fromStrict(item, schema.items)) : value;
  return Object.fromEntries(Object.entries(value).flatMap(([key, item]) => {
    const property = schema.properties?.[key];
    if (!property) return [[key, item]];
    if (item === null && !(schema.required ?? []).includes(key) && !acceptsNull(property)) return [];
    return [[key, fromStrict(item, property)]];
  }));
}
