type ApiRule = { methods: readonly string[]; pattern: RegExp; publicRead?: boolean };
const uuid = "[0-9a-fA-F-]{36}";
const rules: ApiRule[] = [
  { methods: ["GET"], pattern: /^marketplace\/listings$/, publicRead: true },
  { methods: ["GET"], pattern: /^marketplace\/listings\/[^/]+$/, publicRead: true },
  { methods: ["GET"], pattern: /^products\/listings\/available$/, publicRead: true },
  { methods: ["GET"], pattern: /^market-prices\/list$/, publicRead: true },
  { methods: ["GET"], pattern: /^market-prices\/(product|location|compare|average)\/[^/]+$/, publicRead: true },
  { methods: ["GET", "PATCH"], pattern: /^auth\/profile$/ },
  { methods: ["GET"], pattern: /^auth\/users$/ },
  { methods: ["POST"], pattern: new RegExp("^auth/users/" + uuid + "/deactivate$") },
  { methods: ["POST"], pattern: /^farmers\/profile$/ },
  { methods: ["GET", "PATCH"], pattern: /^farmers\/profile\/me$/ },
  { methods: ["POST"], pattern: /^buyers\/profile$/ },
  { methods: ["GET", "PATCH"], pattern: /^buyers\/profile\/me$/ },
  { methods: ["GET"], pattern: /^buyers\/orders$/ },
  { methods: ["GET"], pattern: /^buyers\/search$/ },
  { methods: ["POST"], pattern: /^transporters\/profile$/ },
  { methods: ["GET", "PATCH"], pattern: /^transporters\/profile\/me$/ },
  { methods: ["PATCH"], pattern: /^transporters\/availability$/ },
  { methods: ["GET"], pattern: /^transporters\/available$/ },
  { methods: ["POST"], pattern: /^products\/listings$/ },
  { methods: ["GET"], pattern: /^products\/listings\/mine$/ },
  { methods: ["GET", "PATCH", "DELETE"], pattern: new RegExp("^products/listings/" + uuid + "$") },
  { methods: ["POST"], pattern: /^orders$/ },
  { methods: ["GET"], pattern: /^orders\/(mine|farmer|all)$/ },
  { methods: ["GET"], pattern: new RegExp("^orders/" + uuid + "$") },
  { methods: ["POST"], pattern: new RegExp("^orders/" + uuid + "/items/" + uuid + "/(accept|reject)$") },
  { methods: ["POST"], pattern: new RegExp("^orders/" + uuid + "/cancel$") },
  { methods: ["POST"], pattern: /^payments$/ },
  { methods: ["GET"], pattern: new RegExp("^payments/" + uuid + "$") },
  { methods: ["GET"], pattern: new RegExp("^payments/order/" + uuid + "$") },
  { methods: ["POST"], pattern: new RegExp("^payments/" + uuid + "/(simulate|hold|release|refund)$") },
  { methods: ["POST"], pattern: /^deliveries$/ },
  { methods: ["GET"], pattern: new RegExp("^deliveries/" + uuid + "$") },
  { methods: ["GET"], pattern: new RegExp("^deliveries/order/" + uuid + "$") },
  { methods: ["GET"], pattern: new RegExp("^deliveries/transporter/" + uuid + "$") },
  { methods: ["GET"], pattern: /^deliveries\/pending-assignment$/ },
  { methods: ["POST"], pattern: new RegExp("^deliveries/" + uuid + "/(assign|pickup|collected|in-transit|delivered|failed|cancel|confirm)$") },
  { methods: ["POST"], pattern: /^market-prices$/ },
  { methods: ["GET"], pattern: /^notifications$/ },
  { methods: ["PATCH"], pattern: new RegExp("^notifications/" + uuid + "/read$") },
  { methods: ["POST"], pattern: /^notifications\/send$/ },
  { methods: ["GET"], pattern: /^activity-logs$/ },
  { methods: ["GET"], pattern: /^reports$/ },
];
export function resolveApiRule(method: string, path: string): ApiRule | undefined {
  return rules.find((rule) => rule.methods.includes(method.toUpperCase()) && rule.pattern.test(path));
}
export function isPublicReadRule(rule: ApiRule | undefined): boolean {
  return rule?.publicRead === true;
}
