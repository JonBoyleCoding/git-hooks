{
	description = "Personal pre-commit hooks";

	inputs = {
		nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
		flake-parts.url = "github:hercules-ci/flake-parts";
	};

	outputs = inputs @ {flake-parts, ...}:
		flake-parts.lib.mkFlake {inherit inputs;} {
			systems = inputs.nixpkgs.lib.systems.flakeExposed;

			perSystem = {system, ...}: let
				pkgs = import inputs.nixpkgs {inherit system;};

				python = pkgs.python313;
				pythonPackage = python.withPackages (ps: with ps; [hy typer rich]);

				shellPackages = with pkgs; [
					pre-commit
					mypy
					ruff
					uv
					cocogitto
				];
			in {
				devShells.default = pkgs.mkShell {
					packages = shellPackages ++ [pythonPackage];

					shellHook = ''
						if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
							pre-commit install
						fi
					'';
				};
			};
		};
}
