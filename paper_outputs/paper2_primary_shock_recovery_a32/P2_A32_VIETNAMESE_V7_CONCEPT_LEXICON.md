# Vietnamese V7 concept lexicon

Version: `P2_A32_VIETNAMESE_V7_LEXICON_1.0`. Every mapping targets an existing frozen V7 concept.

No mapping creates `NEW_VIETNAM_ONLY_CONCEPT`; unmapped expressions remain `UNMAPPED_EXISTING_ONTOLOGY` and cannot promote an event.

| Vietnamese expression | Existing V7 concept | Minimum evidence | Context / negative context |
| --- | --- | --- | --- |
| `\bph[a\u00e1]\s+s[a\u1ea3]n\b|m[a\u1ea5]t\s+kh[a\u1ea3]\s+n[a\u0103]ng\s+thanh\s+to[a\u00e1]n` | `BANKRUPTCY_OR_INSOLVENCY` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `\bv[o\u1ee1]\s+n[o\u1ee3]\b|vi\s+ph[a\u1ea1]m\s+ngh[i\u0129]a\s+v[u\u1ee5]\s+thanh\s+to[a\u00e1]n` | `PAYMENT_DEFAULT` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `\b(?:[\u0111d][i\u00ec]nh\s+ch[i\u1ec9]|t[a\u1ea1]m\s+ng[\u1eeb]ng)\s+giao\s+d[i\u1ecb]ch\b` | `FORMAL_TRADING_SUSPENSION` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `(?:ch[a\u00e1]y|v[u\u1ee5]\s+n[o\u1ed5]|n[o\u1ed5]).{0,45}(?:nh[a\u00e0]\s+m[a\u00e1]y|kho|m[o\u1ecf]|c[o\u01a1]\s+s[o\u1edf])|(?:nh[a\u00e0]\s+m[a\u00e1]y|kho|m[o\u1ecf]|c[o\u01a1]\s+s[o\u1edf]).{0,45}(?:ch[a\u00e1]y|n[o\u1ed5])` | `PLANT_FIRE_OR_EXPLOSION` | `LEVEL_1_TITLE_CATEGORY` | `FACILITY_AND_FIRE_OR_EXPLOSION / NEGATION_OR_WRONG_SUBJECT` |
| `(?:t[a\u1ea1]m\s+ng[\u1eeb]ng|d[\u1eeb]ng|[\u0111d][o\u00f3]ng\s+c[\u1eeda]a).{0,45}(?:nh[a\u00e0]\s+m[a\u00e1]y|m[o\u1ecf]|c[o\u01a1]\s+s[o\u1edf]\s+s[a\u1ea3]n\s+xu[a\u1ea5]t)` | `FACTORY_OR_MINE_SHUTDOWN` | `LEVEL_1_TITLE_CATEGORY` | `FACILITY_AND_SHUTDOWN / NEGATION_OR_WRONG_SUBJECT` |
| `\bs[a\u00e1]p\s+nh[a\u1ead]p\b|ch[a\u00e0]o\s+mua\s+c[o\u00f4]ng\s+khai|chuy[e\u1ec3]n\s+[\u0111d][o\u1ed5]i\s+quy[e\u1ec1]n\s+ki[e\u1ec3]m\s+so[a\u00e1]t` | `FORMAL_MERGER_OR_TAKEOVER` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `x[\u1eed]\s+ph[a\u1ea1]t\s+vi\s+ph[a\u1ea1]m\s+h[a\u00e0]nh\s+ch[i\u00ed]nh|thu\s+h[o\u1ed3]i\s+gi[a\u1ea5]y\s+ph[e\u00e9]p` | `REGULATORY_SANCTION_OR_PENALTY` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `ph[a\u00e1]n\s+quy[e\u1ebf]t\s+c[u\u1ee7]a\s+t[o\u00f2]a\s+[a\u00e1]n|ph[a\u00e1]n\s+quy[e\u1ebf]t\s+tr[o\u1ecd]ng\s+t[a\u00e0]i` | `MATERIAL_LITIGATION_JUDGMENT` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `(?:chuy[e\u1ec3]n\s+nh[\u01b0][o\u1ee3]ng|b[a\u00e1]n|mua\s+l[a\u1ea1]i).{0,55}(?:to[a\u00e0]n\s+b[o\u1ed9]|tr[o\u1ecd]ng\s+y[e\u1ebf]u|ph[a\u1ea7]n\s+l[o\u1edb]n|chi\s+ph[o\u1ed1]i).{0,30}(?:t[a\u00e0]i\s+s[a\u1ea3]n|c[o\u00f4]ng\s+ty|v[o\u1ed1]n)` | `MAJOR_ASSET_SALE_OR_ACQUISITION` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `ch[a\u00e0]o\s+b[a\u00e1]n\s+c[o\u1ed5]\s+phi[e\u1ebf]u\s+cho\s+c[o\u1ed5]\s+[\u0111d][o\u00f4]ng\s+hi[e\u1ec7]n\s+h[u\u1eef]u|quy[e\u1ec1]n\s+mua\s+c[o\u1ed5]\s+phi[e\u1ebf]u` | `RIGHTS_OFFERING` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `gi[a\u1ea3]m\s+v[o\u1ed1]n\s+[\u0111d]i[e\u1ec1]u\s+l[e\u1ec7]` | `CAPITAL_REDUCTION` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `(?:h[a\u1ea1]|n[a\u00e2]ng)\s+b[a\u1ead]c\s+t[i\u00ed]n\s+nhi[e\u1ec7]m|r[u\u00fa]t\s+x[e\u1ebf]p\s+h[a\u1ea1]ng\s+t[i\u00ed]n\s+nhi[e\u1ec7]m` | `CREDIT_RATING_ACTION` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `t[a\u1ea5]n\s+c[o\u00f4]ng\s+m[a\u1ea1]ng|r[o\u00f2]\s+r[i\u1ec9]\s+d[u\u1eef]\s+li[e\u1ec7]u|m[a\u00e3]\s+[\u0111d][o\u1ed9]c\s+t[o\u1ed1]ng\s+ti[e\u1ec1]n` | `MATERIAL_CYBER_BREACH` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `(?:ch[a\u1ea5]m\s+d[u\u1ee9]t|h[u\u1ee7]y).{0,35}h[o\u1ee3]p\s+[\u0111d][o\u1ed3]ng\s+(?:l[o\u1edb]n|tr[o\u1ecd]ng\s+y[e\u1ebf]u|quan\s+tr[o\u1ecd]ng)|tr[u\u00fa]ng\s+th[a\u1ea7]u\s+(?:l[o\u1edb]n|tr[o\u1ecd]ng\s+y[e\u1ebf]u)` | `MAJOR_CONTRACT_GAIN_OR_TERMINATION` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `c[o\u1ed5]\s+t[u\u1ee9]c` | `ORDINARY_DIVIDEND` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `b[a\u00e1]o\s+c[a\u00e1]o\s+t[a\u00e0]i\s+ch[i\u00ed]nh|k[e\u1ebf]t\s+qu[a\u1ea3]\s+kinh\s+doanh` | `REGULAR_EARNINGS` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `[\u0111d][a\u1ea1]i\s+h[o\u1ed9]i\s+[\u0111d][o\u1ed3]ng\s+c[o\u1ed5]\s+[\u0111d][o\u00f4]ng` | `ROUTINE_MEETING` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `thay\s+[\u0111d][o\u1ed5]i\s+nh[a\u00e2]n\s+s[u\u1ef1]|b[o\u1ed5]\s+nhi[e\u1ec7]m|mi[e\u1ec5]n\s+nhi[e\u1ec7]m|t[\u1eeb]\s+nhi[e\u1ec7]m` | `ORDINARY_MANAGEMENT` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `b[a\u00e1]o\s+c[a\u00e1]o\s+th[\u01b0][o\u1edd]ng\s+ni[e\u00ea]n|b[a\u00e1]o\s+c[a\u00e1]o\s+qu[a\u1ea3]n\s+tr[i\u1ecb]|b[a\u00e1]o\s+c[a\u00e1]o\s+ph[a\u00e1]t\s+tri[e\u1ec3]n\s+b[e\u1ec1]n\s+v[u\u1eef]ng` | `PERIODIC_REPORTING` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `b[a\u00e1]o\s+c[a\u00e1]o\s+s[o\u1edf]\s+h[u\u1eef]u|giao\s+d[i\u1ecb]ch\s+c[o\u1ed5]\s+phi[e\u1ebf]u\s+c[u\u1ee7]a\s+c[o\u1ed5]\s+[\u0111d][o\u00f4]ng` | `MINOR_SHAREHOLDING` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `thanh\s+to[a\u00e1]n\s+l[a\u00e3]i\s+tr[a\u00e1]i\s+phi[e\u1ebf]u|thanh\s+to[a\u00e1]n\s+g[o\u1ed1]c\s+tr[a\u00e1]i\s+phi[e\u1ebf]u` | `ROUTINE_DEBT_DOCUMENTATION` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `ni[e\u00eam]\s+y[e\u1ebf]t\s+b[o\u1ed5]\s+sung|thay\s+[\u0111d][o\u1ed5]i\s+[\u0111d][i\u1ecb]a\s+ch[i\u1ec9]|thay\s+[\u0111d][o\u1ed5]i\s+t[e\u00ean\s+c[o\u00f4]ng\s+ty` | `ADMINISTRATIVE_LISTING` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `b[a\u00e1]o\s+c[a\u00e1]o.{0,35}mua\s+l[a\u1ea1]i\s+c[o\u1ed5]\s+phi[e\u1ebf]u` | `ROUTINE_REPURCHASE_REPORTING` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `[\u0111d][i\u00ed]nh\s+ch[i\u00ed]nh|thay\s+th[e\u1ebf]\s+t[a\u00e0]i\s+li[e\u1ec7]u` | `CORRECTION_OR_DUPLICATE_UPDATE` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `c[a\u1ead]p\s+nh[a\u1ead]t\s+v[e\u1ec1]|b[o\u1ed5]\s+sung\s+th[o\u00f4]ng\s+tin` | `UPDATE_CHAIN_WITHOUT_DISTINCT_NEW_EVENT` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
| `^\s*(?:[A-Z0-9.]+\s*:\s*)?c[o\u00f4]ng\s+b[o\u1ed1]\s+th[o\u00f4]ng\s+tin\s*$` | `GENERIC_MATERIAL_FORM` | `LEVEL_1_TITLE_CATEGORY` | `NONE / NEGATION_OR_WRONG_SUBJECT` |
