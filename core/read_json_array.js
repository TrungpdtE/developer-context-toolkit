function run(argv) {
  const path = argv[0];
  const key = argv[1];
  ObjC.import("Foundation");

  const data = $.NSData.dataWithContentsOfFile(path);
  if (!data) {
    return "";
  }

  const parsed = $.NSJSONSerialization.JSONObjectWithDataOptionsError(data, 0, null);
  let value = ObjC.deepUnwrap(parsed);

  key.split(".").forEach((part) => {
    value = value && value[part];
  });

  if (!Array.isArray(value)) {
    return "";
  }

  return value.join("\n");
}
