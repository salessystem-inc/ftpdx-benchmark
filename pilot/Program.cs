using FTPDX;
using System.Text.Json;

if (args.Length != 5 || (args[0] != "upload" && args[0] != "download"))
    return 2;
var direction = args[0];
var port = int.Parse(args[1]);
var local = Path.GetFullPath(args[2]);
var workers = int.Parse(args[3]);
var expected = int.Parse(args[4]);
var password = Environment.GetEnvironmentVariable("BENCHMARK_PASSWORD") ?? throw new InvalidOperationException("Missing temporary test password");
using var timeout = new CancellationTokenSource(TimeSpan.FromMinutes(4));
await using var engine = new FtpTransferEngine();
void Log(string message) => Console.WriteLine(message);
await engine.ConnectAsync(new FtpConnectionInfo("127.0.0.1", port, "bench", password, EncryptionOption.PlainFtp), Log, timeout.Token);
TransferResult result;
if (direction == "upload")
{
    result = await engine.UploadPathsAsync(Directory.EnumerateFileSystemEntries(local), "/", workers,
        new UploadOverwritePolicy(false), Log, (_, _, _, _, _) => {}, timeout.Token, enableAutoTurbo: false);
}
else
{
    var targets = Enumerable.Range(0, 83).Select(i => new RemoteSelectionTarget($"/dir-{i:0000}", $"dir-{i:0000}", true, 0));
    result = await engine.DownloadFilteredAsync(targets, "", local, workers, false, Log,
        (_, _) => {}, (_, _, _, _, _) => {}, timeout.Token, enableAutoTurbo: false);
}
Console.WriteLine(JsonSerializer.Serialize(new { result.Completed, result.Skipped, result.Failed, result.WasCanceled, result.AuthFailed, result.SecurityRejected }));
return result.Completed == expected && result.Skipped == 0 && result.Failed == 0 && !result.WasCanceled && !result.AuthFailed && !result.SecurityRejected ? 0 : 1;
