{
  inputs.nixpkgs.url = "github:nixos/nixpkgs/nixos-26.05";
  # The compiler measured: `nix flake update faun` moves to the newest.
  inputs.faun = {
    url = "github:faun-lang/faun";
    inputs.nixpkgs.follows = "nixpkgs";
  };

  outputs =
    {
      self,
      nixpkgs,
      faun,
    }:
    let
      # The measurements read Linux's counters, and Faun's native target is
      # x86-64 Linux.
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      # Its tests are its own repo's to run.
      faunCompiler = faun.packages.${system}.default.overrideAttrs { doCheck = false; };
    in
    {
      devShells.${system}.default = pkgs.mkShell {
        packages = with pkgs; [
          just
          dprint
          fd
          ripgrep
          nixfmt
          python3
          # The languages compared. C is the shell's own gcc.
          faunCompiler
          rustc
          rustfmt
          go
        ];
        # Nixpkgs' gcc turns on fortified calls, stack protectors and the like,
        # which a C compiler elsewhere would not, and which C alone would pay for.
        hardeningDisable = [ "all" ];
        FAUN_REVISION = faun.shortRev or "unknown";
      };
    };
}
