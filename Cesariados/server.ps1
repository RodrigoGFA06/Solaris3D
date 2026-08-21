$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://localhost:8766/")
$listener.Start()

Write-Host "CESARIA ONLINE - http://localhost:8766"
Write-Host "Nao feche esta janela."

while ($listener.IsListening) {

    try {

        $context = $listener.GetContext()

        $request = $context.Request
        $response = $context.Response

        $response.Headers.Add("Access-Control-Allow-Origin","*")
        $response.Headers.Add("Access-Control-Allow-Methods","GET, POST, OPTIONS")
        $response.Headers.Add("Access-Control-Allow-Headers","Content-Type")

        # =========================
        # SITE
        # =========================

        if(
            $request.HttpMethod -eq "GET" -and
            ($request.Url.AbsolutePath -eq "/" -or
             $request.Url.AbsolutePath -eq "/index.html")
        ){

            $html = Get-Content ".\index.html" -Raw

            $bytes =
                [System.Text.Encoding]::UTF8.GetBytes($html)

            $response.ContentType =
                "text/html; charset=utf-8"

            $response.ContentLength64 =
                $bytes.Length

            $response.OutputStream.Write(
                $bytes,
                0,
                $bytes.Length
            )

            $response.Close()

            continue
        }

        # =========================
        # CHAT
        # =========================

        if(
            $request.HttpMethod -eq "POST" -and
            $request.Url.AbsolutePath -eq "/chat"
        ){

            $reader =
                New-Object System.IO.StreamReader(
                    $request.InputStream
                )

            $body =
                $reader.ReadToEnd()

            $reader.Close()

            Write-Host "Mensagem recebida."

            $result =
                Invoke-RestMethod `
                -Uri "http://localhost:11434/api/chat" `
                -Method POST `
                -ContentType "application/json" `
                -Body $body

            $json =
                $result | ConvertTo-Json -Depth 20

            $bytes =
                [System.Text.Encoding]::UTF8.GetBytes(
                    $json
                )

            $response.ContentType =
                "application/json; charset=utf-8"

            $response.ContentLength64 =
                $bytes.Length

            $response.OutputStream.Write(
                $bytes,
                0,
                $bytes.Length
            )

            $response.Close()

            Write-Host "Resposta enviada."

            continue
        }

        $response.StatusCode = 404
        $response.Close()

    }
    catch {

        Write-Host "ERRO: $($_.Exception.Message)"

        try{
            $response.StatusCode = 500
            $response.Close()
        }catch{}

    }
}

