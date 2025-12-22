using CsvHelper;
using Ichimoku.Models;
using Microsoft.SqlServer.Server;
using MongoDB.Bson;
using MongoDB.Driver;
using SharpCompress.Common;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Data;
using System.Drawing;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Net.NetworkInformation;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;
using System.Xml.Linq;
using static System.Net.WebRequestMethods;

namespace Ichimoku
{
    public partial class DataWindow : Form
    {
        public List<string> scripts { get; set; }
        public List<BhavCopyStocks> stockData { get; set; }
        public DataWindow()
        {
            InitializeComponent();
        }
        public IMongoCollection<BhavCopyStocks> GetMongoDB(string CollectionName = "BhavCopy")
        {
             
            var client = new MongoClient("mongodb://gagan:India%40123@rdp.msminnovations.com:27017/?authSource=admin");
            var database = client.GetDatabase("NSE_Data");
            var collection = database.GetCollection<BhavCopyStocks>(CollectionName);
            return collection;
        }
        public IMongoCollection<CustomList> GetMongoDBCustomList(string CollectionName = "BhavCopy")
        {

            var client = new MongoClient("mongodb://gagan:India%40123@rdp.msminnovations.com:27017/?authSource=admin");
            var database = client.GetDatabase("NSE_Data");
            var collection = database.GetCollection<CustomList>(CollectionName);
            return collection;
        }

        public IMongoCollection<BhavCopyDownload> GetMongoDBImport()
        {
            string collectionname = "BhavCopy";
            var client = new MongoClient("mongodb://gagan:India%40123@rdp.msminnovations.com:27017/?authSource=admin");
            var database = client.GetDatabase("NSE_Data");
            var collection = database.GetCollection<BhavCopyDownload>(collectionname);
            return collection;
        }
        private   List<BhavCopyStocks>  GetData(string stock)
        {
            
            
            var filter = Builders<BhavCopyStocks>.Filter.Eq(e => e.TckrSymb, stock);
            var findOptions = new FindOptions { BatchSize = 365 };
            var collection = GetMongoDB();
            List<BhavCopyStocks> documents =   collection.Find<BhavCopyStocks>(filter,findOptions).SortBy(e => e.BizDt) .ToList();
            stockData = documents;
            return stockData;
           
        }
        private  void getSymbols(string symbolname)
        {
            
            var collection = GetMongoDB();
             var filter = Builders<BhavCopyStocks>.Filter.Where(e => e.SctySrs== "EQ" || e.SctySrs == "Index");
            var distinctCities =   collection
                    .DistinctAsync<string>("TckrSymb", filter)
                    .Result
                    .ToListAsync();
            scripts = new List<string>();
            foreach (string s in distinctCities.Result)
            {
                 
                scripts.Add(s);
                listBox1.Items.Add(s);
            }

            GetCustomList();




        }
        private void DataWindow_Load(object sender, EventArgs e)
        {
             
       
           
            getSymbols("");
            
        }

         

        private string   Maxcalc(int days,DateTime dated)
        {
            List<BhavCopyStocks> data = stockData;
            var nineday = data.OrderByDescending(e=> e.BizDt) .Where(e => e.BizDt <= dated).Take(days).Max(q => q.HghPric);
            return nineday==null ? "0" : nineday.ToString();
        }
        private string Mincalc(int days, DateTime dated)
        {
            List<BhavCopyStocks> data = stockData;
            var nineday = data.OrderByDescending(e => e.BizDt).Where(e => e.BizDt <= dated).Take(days) .Min(q => q.LwPric);
            return nineday == null ? "0" : nineday.ToString();
        }
        private double GetpriceValues(int days, DateTime dated)
        {
            List<BhavCopyStocks> data = stockData;
            var nineday = data.OrderByDescending(e => e.BizDt).Where(e => e.BizDt <= dated).Take(days).OrderBy(e => e.BizDt).First().ClsPric;
            return nineday == null ? 0 : double.Parse(nineday.ToString());
        }
private string SenkuaSpanA(List<BhavCopyStocks> document, DateTime dated)
        {
            

            var day9 = document.OrderByDescending(e => e.BizDt).Where(e => e.BizDt < dated).Take(26).OrderBy(e => e.BizDt).First().Day9SMA;
            var day26 = document.OrderByDescending(e => e.BizDt).Where(e => e.BizDt < dated).Take(26).OrderBy(e => e.BizDt).First().Day26SMA;
            var senku = (decimal.Parse(day9) + decimal.Parse(day26)) / 2;
            return senku == null ? "0" : senku.ToString("0.00") ;

        }
        private string SenkuaSpanB(List<BhavCopyStocks> document, DateTime dated)
        {


            var day9 = document.OrderByDescending(e => e.BizDt).Where(e => e.BizDt < dated).Take(26).OrderBy(e => e.BizDt).FirstOrDefault().HH52;
            var day26 = document.OrderByDescending(e => e.BizDt).Where(e => e.BizDt < dated).Take(26).OrderBy(e => e.BizDt).FirstOrDefault().LL52;
            var senku = (decimal.Parse(day9) + decimal.Parse(day26)) / 2;
            return senku == null ? "0" : senku.ToString("0.00");

        }

        private string Get10DaysOldClosing(List<BhavCopyStocks> document, DateTime dated)
        {
            var day10 = document.OrderByDescending(e => e.BizDt).Where(e => e.BizDt < dated).Take(10).OrderBy(e => e.BizDt).FirstOrDefault().ClsPric;
            return day10 == null ? "0" : decimal.Parse( day10).ToString("0.00");
        }

        private string Chikou(DateTime dated)
        {
            List<BhavCopyStocks> data = stockData;

            var chikou = data.OrderBy(e => e.BizDt).Where(e => e.BizDt > dated).Take(26).OrderByDescending(e => e.BizDt).FirstOrDefault();
            return chikou == null ? "0" : chikou.ClsPric;

        }
        private void SetChLower(List<BhavCopyStocks> document)
        {
            foreach (BhavCopyStocks doc in document)
            {
                var chlower = document.OrderBy(e => e.BizDt).Where(e => e.BizDt > doc.BizDt).Take(9).OrderByDescending(e => e.BizDt).FirstOrDefault();
                if (chlower!=null)
                doc.CHLower = chlower.ClsPric ==null ? "" : decimal.Parse(chlower.ClsPric).ToString("0.00");

}

        }

        private void GenerateData(string symbol)
        {

            dataGridView1.Visible = false;
            if (symbol.Length == 0)
                return;
            List<BhavCopyStocks> data = GetData(symbol);
            int day1 = 0;
            DateTime maxdate = data.Max(q => q.BizDt);
            for (int i1 = 1; i1 <= 53; i1++)
            {
                BhavCopyStocks bc = new BhavCopyStocks();
                if (maxdate.AddDays(i1).DayOfWeek == DayOfWeek.Saturday || maxdate.AddDays(i1).DayOfWeek == DayOfWeek.Sunday)
                {

                }
                else
                {
                    toolStripStatusLabel2.Text = "Creating Temporary data...";
                    Application.DoEvents();
                    bc.BizDt = maxdate.AddDays(i1);
                    bc.TckrSymb = symbol;
                    day1++;
                    data.Add(bc);
                }
                
            }
            int i = 0;
            
            foreach (var document in data)
            {
                i++;
               document.HH9  = i < 9 ? "" : Maxcalc(9, document.BizDt);
                
                double senkub = ((double.Parse(Maxcalc(26, document.BizDt)) + double.Parse(Mincalc(26, document.BizDt))) / 2);
                document.LL9 = i < 9 ? "" :  Mincalc(9, document.BizDt);
                document.HH26 = i < 26 ? "" : Maxcalc(26, document.BizDt);
                document.LL26 = i < 26 ? "" : Mincalc(26, document.BizDt);
                document.HH52 = i < 52 ? "" : Maxcalc(52, document.BizDt);
                document.LL52 = i < 52 ? "" : Mincalc(52, document.BizDt);

                document.Day9SMA = i < 9 ? "" : ((double.Parse(document.HH9) + double.Parse(document.LL9)) / 2).ToString("0.00");
                document.Day26SMA = i < 26 ? "" : ((double.Parse(document.HH26) + double.Parse(document.LL26)) / 2).ToString("0.00");
                document.SenkouSpanA = i < 52 ? "" : SenkuaSpanA(data,document.BizDt) ;
                document.SenkouSpanB = i < 78 ? "" : SenkuaSpanB(data, document.BizDt); ; ;
                //document.Day52SMA = i < 52 ? "" : ((double.Parse(document.HH52) + double.Parse(document.LL52)) / 2).ToString("0.00");
                document.Cross9and26 = i <26 ? "" :  ((double.Parse(document.Day9SMA) - double.Parse(document.Day26SMA))).ToString("0.00");
                document.ChikouSpan = i < 22 ? "" : Chikou(document.BizDt);
                if (document.ClsPric != null)
                document.Price9 = i < 9  && document.Day9SMA.Length ==0 ? "" : (double.Parse(document.ClsPric) - double.Parse(document.Day9SMA)).ToString("0.00");
                if (document.ClsPric != null)
                    document.Price26 = i < 26  && document.Day26SMA.Length == 0 ? "" : (double.Parse(document.ClsPric) - double.Parse(document.Day26SMA)).ToString("0.00");
                if (document.ClsPric != null)
                    document.PriceSpanA = i < 78 && document.SenkouSpanA.Length == 0 ? "" : (double.Parse(document.ClsPric) - double.Parse(document.SenkouSpanA)).ToString("0.00");
                if (document.ClsPric != null)
                    document.PriceSpanB = i < 78 && document.SenkouSpanB.Length == 0 ? "" : (double.Parse(document.ClsPric) - double.Parse(document.SenkouSpanB)).ToString("0.00");
if (document.ClsPric != null)
                    document.ChikouBullish = i < 26   ? "" : (double.Parse(document.ClsPric) - GetpriceValues(26, document.BizDt)).ToString("0.00");
if (document.ClsPric != null)
                    document.ChikouPosition = i < 26   ? "" : (GetpriceValues(26, document.BizDt)).ToString("0.00");
                document.KumoFutureSpanA = i < 26 ? "" : ((double.Parse(document.Day9SMA) + double.Parse(document.Day26SMA))/2).ToString("0.00");
                document.KumoFutureSpanB = i < 52 ? "" : ((double.Parse(document.HH52) + double.Parse(document.LL52)) / 2).ToString("0.00");
document.KumoFutureCross = i < 52 ? "" : ((double.Parse(document.KumoFutureSpanA) - double.Parse(document.KumoFutureSpanB)) ).ToString("0.00");
                document.Ch_Posn = i < 10 ? "" : Get10DaysOldClosing(data, document.BizDt);
                if (document.ClsPric != null)
                    document.Bul_Bear = i < 10 ? "" : (decimal.Parse( document.ClsPric) - decimal.Parse(document.Ch_Posn)).ToString("0.00");
                toolStripStatusLabel2.Text = "Preparing.." + document.TckrSymb + "->" + document.BizDt;
                Application.DoEvents();

            }
            SetChLower(data);
            dataGridView1.DataSource = data.OrderBy(e => e.BizDt).ToList();
            SetGridColor();
        }
       
        private void SetGridColor()
        {
            dataGridView1.ScrollBars = ScrollBars.Both;
            dataGridView1.Columns[0].Visible = false;
            dataGridView1.Columns[2].Visible = false;
            dataGridView1.Columns[3].Visible = false;

            for (int i2 = 0; i2 <= dataGridView1.Columns.Count - 1; i2++)
            {
                // Store Auto Sized Widths:
                dataGridView1.Columns[i2].AutoSizeMode = DataGridViewAutoSizeColumnMode.None;
                // Set Width to calculated AutoSize value:
                dataGridView1.Columns[i2].Width = 75;

                toolStripStatusLabel2.Text = "Resizing";
                Application.DoEvents();
            }
            dataGridView1.Columns[7].DefaultCellStyle.BackColor = Color.FromArgb(189, 238, 239);
            dataGridView1.Columns[8].DefaultCellStyle.BackColor = Color.FromArgb(189, 238, 239);
            dataGridView1.Columns[9].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#92D050");
            dataGridView1.Columns[10].DefaultCellStyle.BackColor = Color.FromArgb(189, 238, 239);
            dataGridView1.Columns[11].DefaultCellStyle.BackColor = Color.FromArgb(189, 238, 239);
            dataGridView1.Columns[12].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#92D050");
            dataGridView1.Columns[13].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#92D050");
            dataGridView1.Columns[14].DefaultCellStyle.BackColor = Color.FromArgb(189, 238, 239);
            dataGridView1.Columns[15].DefaultCellStyle.BackColor = Color.FromArgb(189, 238, 239);
            dataGridView1.Columns[16].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#92D050");
            dataGridView1.Columns[17].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#B8CCE4");
            dataGridView1.Columns[18].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#F2DCDB");
            dataGridView1.Columns[19].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#F4B084");
            dataGridView1.Columns[20].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#F8CBAD");
            dataGridView1.Columns[21].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#CCFFFF");
            dataGridView1.Columns[22].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#CCFFFF");
            dataGridView1.Columns[23].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#CCFFFF");
            dataGridView1.Columns[24].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#92D050" );
            dataGridView1.Columns[25].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#CCFFFF");
            dataGridView1.Columns[26].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#CCFFFF");
            dataGridView1.Columns[27].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#92D050");
            dataGridView1.Columns[28].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#C6E0B4");
            dataGridView1.Columns[29].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#A9D08E");
            dataGridView1.Columns[30].DefaultCellStyle.BackColor = ColorTranslator.FromHtml("#548235");
            dataGridView1.Columns[30].DefaultCellStyle.ForeColor = ColorTranslator.FromHtml("#fff");
            toolStripStatusLabel2.Text = "Ready";
            dataGridView1.Visible = true;
        }

        private  async Task GetCustomList()
        {
            var collection = GetMongoDBCustomList("CustomList");
            var filter = Builders<CustomList>.Filter.Empty;
            var customl =  await  collection.Find(filter).ToListAsync();
            listBox2.Items.Clear();
            foreach (CustomList s in customl.OrderBy(e => e.symbol))
            {

                
                listBox2.Items.Add(s.symbol);
            }

           
            
        }
        private void textBox1_TextChanged(object sender, EventArgs e)
        {
             
            listBox1.BeginUpdate();
            listBox1.Items.Clear();
            foreach (string str in scripts)
            {
                if (str.Contains(textBox1.Text))
                {
                    listBox1.Items.Add(str);
                }
            }
            listBox1.EndUpdate();

        }

        private void toolStripButton1_Click(object sender, EventArgs e)
        {
            using (OpenFileDialog openFileDialog = new OpenFileDialog())
            {
                // 1. Initial configuration
                openFileDialog.InitialDirectory = @"c:\";
                    
                openFileDialog.Title = "Select a Bhavcopy CSV File";
                openFileDialog.Filter = "Text files (*.txt)|*.csv|All files (*.*)|*.*";
                openFileDialog.FilterIndex = 1;
                openFileDialog.RestoreDirectory = true;

                // 2. Show the dialog and check if the user clicked 'OK'
                if (openFileDialog.ShowDialog() == DialogResult.OK)
                {
                    // 3. Retrieve the selected file path
                    string filePath = openFileDialog.FileName;

                    // Example: Read the file content
                    string fileContent = System.IO.File.ReadAllText(filePath);
                    if (fileContent.StartsWith("Index"))
                    {
                        ProcessIndexImport(filePath);

                        return;
                    }
                    var collection = GetMongoDBImport();
                    using (var reader = new StreamReader(filePath))
                    using (var csv = new CsvReader(reader, CultureInfo.InvariantCulture))
                    {
                        var records = csv.GetRecords<BhavCopyDownload>().ToList();
                        var options = new UpdateOptions { IsUpsert = true };
                        foreach (var r in records)
                        {
                            toolStripStatusLabel2.Text = "Importing " + r.TckrSymb;
                            Application.DoEvents();
                        var filter = Builders<BhavCopyDownload>.Filter.Where(m => m.TckrSymb == r.TckrSymb && m.BizDt == r.BizDt /*add more conditions*/);
                            var update = Builders<BhavCopyDownload>.Update.Set(m => m.ClsPric, r.ClsPric.Replace("-", ""))
                            .Set(m => m.HghPric, r.HghPric.Replace("-",""))
                            .Set( m=> m.BizDt,   r.BizDt)
                            .Set(m => m.OpnPric, r.OpnPric.Replace("-", ""))
                            .Set(m => m.LwPric, r.LwPric.Replace("-", ""))
                        .Set(m => m.TtlTradgVol, r.TtlTradgVol.Replace("-", ""));

                        collection.UpdateOneAsync(filter,update,options); // Use BulkWrite for very large datasets

                    }

                        toolStripStatusLabel2.Text = "Ready";


                    }

                    MessageBox.Show("Import Complated");
                }
            }
        }
        private void ProcessIndexImport(string filePath)
        {
            var collection = GetMongoDBImport();

            using (var reader = new StreamReader(filePath))
            using (var csv = new CsvReader(reader, CultureInfo.InvariantCulture))
            {
                var records = csv.GetRecords<BhavCopyIndexDownload>().ToList();
                foreach ( var gv in records )
                {
                    toolStripStatusLabel2.Text = "Importing " + gv.Index_Name;
                    Application.DoEvents();
                    var date = DateTime.ParseExact(gv.Index_Date, "dd-MM-yyyy", CultureInfo.InvariantCulture)
                         .ToString("yyyy-MM-dd");
                    var filter = Builders<BhavCopyDownload>.Filter.Where(x => x.TckrSymb==gv.Index_Name && x.BizDt == date);
                    var update = Builders<BhavCopyDownload>.Update
                        .Set(x => x.TckrSymb, gv.Index_Name)
                        .Set(x => x.OpnPric, gv.Open_Index_Value)
                        .Set(x => x.LwPric, gv.Low_Index_Value)
                        .Set(x => x.ClsPric, gv.Closing_Index_Value)
                        .Set(x => x.SctySrs, "Index")
                        .Set(x => x.HghPric, gv.High_Index_Value)
                        .Set(x => x.BizDt, date)
                        .Set(x => x.TtlTradgVol, gv.Volume);


                    var options = new UpdateOptions { IsUpsert = true };

                    collection.UpdateOneAsync(filter, update, options);
                }
                toolStripStatusLabel2.Text = "Ready";
                MessageBox.Show("Import Complated");


            }
        }

        private void toolStripButton2_Click(object sender, EventArgs e)
        {
            GenerateData(listBox1.Text);
        }

        private void textBox1_KeyUp(object sender, KeyEventArgs e)
        {
            if (e.KeyValue == 13)
            {
                if (listBox1.Items.Count > 0)
                {
                    listBox1 .SelectedIndex = 0;
                    GenerateData(listBox1.Text);
                }
                
                
            }
        }

        private void listBox1_SelectedIndexChanged(object sender, EventArgs e)
        {
            if (dataGridView1.DataSource == null)
                dataGridView1.DataSource = GetData(listBox1.Text);
            toolStripStatusLabel1.Text = listBox1.Text;
            toolStripStatusLabel2.Text = "Preparing Data";
            Application.DoEvents();
            GenerateData(listBox1.Text);

        }

        private void listBox2_KeyPress(object sender, KeyPressEventArgs e)
        {

        }

        private void listBox2_KeyUp(object sender, KeyEventArgs e)
        {
            if (e.KeyData == Keys.Delete)
            {

                var collection = GetMongoDBCustomList("CustomList");
                var filter = Builders<CustomList>.Filter.Where(d=> d.symbol == listBox2.Text);
                collection.DeleteOneAsync(filter);
                listBox2.Items.Remove(listBox2.Text);
            }



        }

        private void listBox1_KeyPress(object sender, KeyPressEventArgs e)
        {
            if (e.KeyChar == 43)
            {
                var collection = GetMongoDBCustomList("CustomList");
                var filter = Builders<CustomList>.Filter.Where(e1 => e1.symbol == listBox1.Text);
                var update = Builders<CustomList>.Update
                       .Set(x => x.symbol, listBox1.Text);

                var options = new UpdateOptions { IsUpsert = true };
                var newPerson = new CustomList { symbol = listBox1.Text};
                  collection.UpdateOne(filter, update,options);
                //listBox2.Items.Add(listBox1.Text);
                GetCustomList();
            }
        }

        private void listBox2_SelectedIndexChanged(object sender, EventArgs e)
        {
            GenerateData(listBox2.Text);
        }

        private void dataGridView1_CellContentClick(object sender, DataGridViewCellEventArgs e)
        {

        }

        private void dataGridView1_RowPostPaint(object sender, DataGridViewRowPostPaintEventArgs e)
        {
            var grid = sender as DataGridView;
            var rowIdx = (e.RowIndex + 1).ToString();

            var centerFormat = new StringFormat()
            {
                // right alignment might actually make more sense for numbers
                Alignment = StringAlignment.Center,
                LineAlignment = StringAlignment.Center
            };

            var headerBounds = new Rectangle(e.RowBounds.Left, e.RowBounds.Top, grid.RowHeadersWidth, e.RowBounds.Height);
            e.Graphics.DrawString(rowIdx, this.Font, SystemBrushes.ControlText, headerBounds, centerFormat);
        }
    }
}
