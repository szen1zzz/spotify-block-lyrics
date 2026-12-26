{ pkgs ? import <nixpkgs> {} }:

pkgs.python3Packages.buildPythonApplication {
  pname = "spotify-block-lyrics";
  version = "0.2.0";
  pyproject = true;

  src = pkgs.lib.cleanSourceWith {
    src = ./.;
    filter = path: type:
      let name = baseNameOf path; in
      !(builtins.elem name [ ".git" ".venv" "dist" "build" "__pycache__" "result" ])
      && !(pkgs.lib.hasSuffix ".egg-info" name);
  };

  build-system = [ pkgs.python3Packages.setuptools ];
  dependencies = [ pkgs.python3Packages.pillow ];
  nativeBuildInputs = [ pkgs.makeWrapper ];

  doCheck = true;
  checkPhase = ''
    runHook preCheck
    python -m unittest discover -s tests -v
    runHook postCheck
  '';
  pythonImportsCheck = [ "spotify_block_lyrics" ];

  postFixup = ''
    test -f "${pkgs.dejavu_fonts}/share/fonts/truetype/DejaVuSansMono-Bold.ttf"
    wrapProgram "$out/bin/spotify-block-lyrics" \
      --prefix PATH : "${pkgs.lib.makeBinPath [ pkgs.playerctl pkgs.fontconfig ]}" \
      --set-default SPOTIFY_BLOCK_LYRICS_FONT "${pkgs.dejavu_fonts}/share/fonts/truetype/DejaVuSansMono-Bold.ttf"
  '';

  meta = {
    description = "Individual Spotify lyrics words rendered in terminal block lettering";
    homepage = "https://github.com/szen1zzz/spotify-block-lyrics";
    license = pkgs.lib.licenses.mit;
    platforms = pkgs.lib.platforms.linux;
    mainProgram = "spotify-block-lyrics";
  };
}
