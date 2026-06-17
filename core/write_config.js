function run(argv) {
  const app = Application.currentApplication();
  app.includeStandardAdditions = true;

  const path = argv[0];
  const selected = new Set(argv.slice(1));
  let existing = {};

  try {
    existing = JSON.parse(app.read(Path(path)));
  } catch (error) {
    existing = {};
  }

  Object.keys(existing).forEach((key) => {
    existing[key] = selected.has(key);
  });

  selected.forEach((key) => {
    existing[key] = true;
  });

  const output = JSON.stringify(existing, null, 2) + "\n";
  app.doShellScript(`/bin/mkdir -p ${quote(Path(path).toString().replace(/\/[^\/]+$/, ""))}`);
  app.doShellScript(`/usr/bin/printf %s ${quote(output)} > ${quote(path)}`);
}

function quote(value) {
  return "'" + String(value).replace(/'/g, "'\\''") + "'";
}
