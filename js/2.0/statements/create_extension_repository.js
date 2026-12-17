function GenerateCreateExtensionRepository(options = {}) {
	return Diagram([
		Stack([
			Sequence([
				Keyword("CREATE"),
				GenerateOrReplace(),
				Keyword("EXTENSION REPOSITORY"),
				GenerateIfNotExists()
			]),
			Choice(0, [
				Expression("host-name"),
				Sequence([
					Expression("extension-repository-name"),
					Optional(Keyword("WITH"), "skip"),
					Keyword("PREFIX"),
					Expression("'prefix'"),
					Optional(
						Sequence([
							Optional(Keyword("USING"), "skip"),
							Keyword("PUBLIC"),
							Choice(0, [
								Keyword("KEY"),
								Keyword("KEYS")
							]),
							OneOrMore(Expression("'public-key'"), Keyword(","))
						]),
						"skip"
					)
				])
			])
		])
	]);
}

function Initialize(options = {}) {
	document.getElementById("rrdiagram").classList.add("limit-width");
	document.getElementById("rrdiagram").innerHTML = GenerateCreateExtensionRepository(options).toString();
}

function Refresh(node_name, set_node) {
	options[node_name] = set_node;
	Initialize(options);
}

options = {};
Initialize();
